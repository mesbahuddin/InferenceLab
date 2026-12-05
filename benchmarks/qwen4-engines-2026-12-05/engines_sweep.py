"""Qwen4 35B-A3B on three engines, RTX 4070 Ti SUPER (16 GB), i9-14900KF, 32 GB DDR5:

  unsloth   Unsloth llama.cpp b12966 (the launcher's engine): UD-IQ4_XS, --moe-cache-mib auto, f16 KV
  mainline  llama.cpp b13004 (2026-12-05): UD-IQ4_XS, a fixed --moe-cache-mib (mainline has no auto), f16 KV, MTP or not
  strata    Strata 0.2.26 / engine 0.1.74: our UD-IQ4_XS on its qwen4exp engine (int8 or fp16 KV), and Strata's own
            Balanced .strata pack on strata-q4-lite; each also with the Loop add-on (2 passes)

Every engine is measured the same way from the client, with streaming: after a 256-token warm-up, three 1,024-token
generations (decode tok/s between the first and last streamed token), then reading prompts of ~9K and ~33K tokens
with a unique first line so no cache helps (prompt tok/s from the time to the first token). Strata's own server
(serve/server.py from the v0.2.26 source, run on the Strata app's bundled Python) puts the OpenAI API in front of
its engines, as the launcher does for Gyro-S; the llama.cpp servers are their own.

Usage: python -I engines_sweep.py [case ...]      (default: all cases; results append to engines.jsonl)
"""
import json
import os
import random
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
Q = LAB / "models/qwen4"
MODEL = Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"
PORT = 18084
URL = f"http://127.0.0.1:{PORT}"
LOCAL = Path(os.environ["LOCALAPPDATA"])
STRATA_PY = LOCAL / "Strata/components/control/0.1.70/python/python.exe"
STRATA_SERVER = LAB / "downloads/strata-0.2.26/src/terminal/serve/server.py"
(HERE / "logs").mkdir(exist_ok=True)


def llama(exe, ctx, cache, mtp=0):
    spec = ["--spec-type", "draft-mtp", "--spec-draft-n-max", str(mtp)] if mtp else ["--spec-type", "none"]
    moe = ["--moe-cache-mib", str(cache)] if cache else []
    return [str(LAB / "engines" / exe / "llama-server.exe"), "--model", str(MODEL), "--mmproj", str(Q / "mmproj-BF16.gguf"),
            "--alias", "qwen4-35b-a3b", "--ctx-size", str(ctx), "--parallel", "1", "--fit", "on", "--fit-target", "768", *moe,
            "--flash-attn", "on", "--cache-type-k", "f16", "--cache-type-v", "f16", "--cache-ram", "0", "--jinja", *spec,
            "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(PORT)]


def strata(case):
    return [str(STRATA_PY), "-u", str(STRATA_SERVER), "--engine", "strata", "--config", str(HERE / "configs" / f"{case}.json"),
            "--parallel", "1", "--shutdown-timeout", "3", "--host", "127.0.0.1", "--port", str(PORT)]


U, M = "unsloth-b12966-mix-e49c75f", "llama-b13004-cuda13.5"
CASES = {
    "unsloth-64k": llama(U, 65536, "auto"),
    "unsloth-128k": llama(U, 131072, "auto"),
    "unsloth-256k": llama(U, 262144, "auto"),
    # mainline takes only a fixed cache size, and a fixed size skips the fit margin: these sit ~600 MiB under what auto chose.
    "mainline-64k": llama(M, 65536, 8704),
    "mainline-64k-mtp1": llama(M, 65536, 8192, mtp=1),
    "mainline-64k-plain": llama(M, 65536, None),
    "mainline-128k": llama(M, 131072, 7000),
    "mainline-256k": llama(M, 262144, 3500),
}
CASES.update({c: strata(c) for c in (
    "strata-gguf-int8-64k", "strata-gguf-fp16-64k", "strata-gguf-int8-128k", "strata-gguf-int8-256k", "strata-gguf-int8-loop-64k",
    "strata-balanced-64k", "strata-balanced-128k", "strata-balanced-256k", "strata-balanced-loop-64k",
    "strata-gguf-int8-mtp-64k", "strata-gguf-int8-mtp-128k", "strata-gguf-int8-mtp-256k",
    "strata-balanced-mtp-64k", "strata-balanced-mtp-128k", "strata-balanced-mtp-256k")})
CASES["unsloth-64k-again"] = CASES["unsloth-64k"]          # the baseline again at the end, to show drift

SAMPLING = {"temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0}
GEN = ("Write a C module for an STM32F4 that drives a WS2812B LED strip from TIM3 PWM with DMA: the bit timing maths, "
       "the buffer layout, the DMA half/complete callbacks for double buffering, and a function to set one pixel.")
SRC = LAB / "runscript/InferenceLab.Gui"
READ9 = (SRC / "Profile.cs").read_text(encoding="utf-8") * 2
READ33 = "\n\n".join(p.read_text(encoding="utf-8") for p in sorted(SRC.glob("*.cs")))[:120000]


def stream(body, timeout=900):
    """One streamed request: (seconds to the first token, seconds from the first to the last token, tokens, usage)."""
    body = {"stream": True, "stream_options": {"include_usage": True}, **SAMPLING, **body}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0 = time.perf_counter()
    first = last = None
    chunks, usage, text = 0, {}, []
    with urllib.request.urlopen(req, timeout=timeout) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:") or line == "data: [DONE]":
                continue
            d = json.loads(line[5:])
            usage = d.get("usage") or usage
            for c in d.get("choices") or []:
                delta = c.get("delta") or {}
                piece = delta.get("content") or delta.get("reasoning_content") or delta.get("reasoning")
                if piece:
                    text.append(piece)
                    now = time.perf_counter()
                    first = first or now
                    last = now
                    chunks += 1
    tokens = usage.get("completion_tokens") or chunks
    stream.last_text, stream.last_chunks = "".join(text), chunks
    return (first or time.perf_counter()) - t0, (last - first) if first and last else 0, tokens, usage


def wait_ready(proc, limit=900):
    start = time.perf_counter()
    while True:
        if proc.poll() is not None:
            raise RuntimeError(f"server exited with {proc.returncode}")
        try:
            d = json.load(urllib.request.urlopen(URL + "/v1/models", timeout=3))
            if d.get("data"):
                try:                                    # Strata's server answers /v1/models before the engine is loaded
                    h = json.load(urllib.request.urlopen(URL + "/health", timeout=3))
                    if isinstance(h, dict) and str(h.get("status", "ok")).lower() not in ("ok", "ready"):
                        raise ValueError(h.get("status"))
                except urllib.error.HTTPError:
                    pass
                return round(time.perf_counter() - start, 1)
        except Exception:
            pass
        if time.perf_counter() - start > limit:
            raise RuntimeError("server did not become ready")
        time.sleep(1)


def stop(proc):
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
    try:
        proc.wait(30)
    except subprocess.TimeoutExpired:
        pass
    for name in ("llama-server.exe", "strata.exe", "strata-q4-lite.exe"):      # an engine its server did not take down
        subprocess.run(["taskkill", "/IM", name, "/F"], capture_output=True)


def run(name):
    log_path = HERE / "logs" / f"{name}.log"
    log = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(CASES[name], stdout=log, stderr=subprocess.STDOUT, cwd=Path(CASES[name][0]).parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    row = {"case": name}
    try:
        row["load_s"] = wait_ready(proc)
        ttft, dur, n, _ = stream({"messages": [{"role": "user", "content": "Write a Python function that parses a CSV line with "
                                                "quoted fields, with a docstring and three tests."}], "max_tokens": 256})
        row["warmup_tps"] = round((n - 1) / dur, 1) if dur else None
        row["vram_mib"] = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                             capture_output=True, text=True).stdout.split()[0])
        decode = []
        for i in range(3):
            ttft, dur, n, _ = stream({"messages": [{"role": "user", "content": GEN}], "max_tokens": 1024, "seed": 7 + i})
            decode.append(round((n - 1) / dur, 1) if dur else 0)
            if i == 0:                                   # one answer per engine, to check it is real text, and the token count against the stream
                (HERE / "logs" / f"{name}.answer.txt").write_text(stream.last_text, encoding="utf-8")
                row["tokens_vs_chunks"] = [n, stream.last_chunks]
        row.update(decode=decode, decode_median=statistics.median(decode))
        for label, text in (("read9k", READ9), ("read33k", READ33)):
            nonce = f"Request {random.randrange(10**9)}. "
            ttft, dur, n, usage = stream({"messages": [{"role": "user", "content": nonce + "Summarise this code in one sentence.\n\n" + text}],
                                          "max_tokens": 8, "chat_template_kwargs": {"enable_thinking": False}, "reasoning_effort": "none"})
            p = usage.get("prompt_tokens")
            row[label] = {"tokens": p, "s": round(ttft, 2), "tps": round(p / ttft) if p and ttft else None}
    except Exception as error:
        row["error"] = str(error)[:300]
    finally:
        stop(proc)
        log.close()
    with open(HERE / "engines.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    time.sleep(5)


if __name__ == "__main__":
    for c in sys.argv[1:] or list(CASES):
        run(c)
