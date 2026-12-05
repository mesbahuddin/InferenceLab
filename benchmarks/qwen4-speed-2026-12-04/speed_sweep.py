"""Qwen4 35B-A3B speed sweep on the RTX 4070 Ti SUPER workstation (i9-14900KF, 32 GB DDR5-6600): CPU threads, affinity
and MoE cache size. The accuracy run showed the GPU at ~150 W of 285 W while decoding, with all routed experts in host
RAM, so the CPU side sets the pace, and the engine defaulted to 24 threads (8 P-cores plus 16 E-cores).

Each variant starts the engine with the launcher's Qwen4 arguments (64K, one slot, Default thinking) plus its changes,
sends the 256-token warm-up, then three generation runs (same prompt and seed, 1,024 tokens) and one prompt-reading
run (~8K tokens). The baseline runs first and last to show drift. On Windows the 14900KF's P-cores are logical CPUs
0-15 (two per core) and the E-cores 16-31, so mask 0x5555 is one thread per P-core.

Usage: python -I speed_sweep.py [variant ...]
"""
import json
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
EXE = LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe"
Q = LAB / "models/qwen4"
PORT = 18082
URL = f"http://127.0.0.1:{PORT}"


def args(ctx="65536", cache="auto", kv="f16"):
    return [str(EXE), "--model", str(Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"),
            "--mmproj", str(Q / "mmproj-BF16.gguf"), "--alias", "qwen4-35b-a3b", "--ctx-size", ctx, "--parallel", "1",
            "--fit", "on", "--fit-target", "768", "--moe-cache-mib", cache, "--flash-attn", "on",
            "--cache-type-k", kv, "--cache-type-v", kv, "--cache-ram", "0", "--jinja",
            "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0", "--spec-type", "none",
            "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(PORT)]


P1 = ["-C", "0x5555", "--cpu-strict", "1"]          # one thread per P-core
P2 = ["-C", "0xFFFF", "--cpu-strict", "1"]          # both threads of every P-core
VARIANTS = {
    "base":            (args(), []),
    "t8":              (args(), ["-t", "8"]),
    "t8-pcores":       (args(), ["-t", "8", *P1]),
    "t8-pcores-tb24":  (args(), ["-t", "8", *P1, "-tb", "24"]),
    "t8-pcores-poll":  (args(), ["-t", "8", *P1, "--poll", "100"]),
    "t12":             (args(), ["-t", "12"]),
    "t16":             (args(), ["-t", "16"]),
    "t16-pcores-ht":   (args(), ["-t", "16", *P2]),
    "t32":             (args(), ["-t", "32"]),
    "cache8704":       (args(cache="8704"), []),
    "cache9216":       (args(cache="9216"), []),
    "ctx32k":          (args(ctx="32768"), []),
    # Longer contexts: what the KV cache takes from the MoE cache, at f16 and 8-bit.
    "ctx64k-q8":       (args(kv="q8_0"), []),
    "ctx128k":         (args(ctx="131072"), []),
    "ctx128k-q8":      (args(ctx="131072", kv="q8_0"), []),
    "ctx256k":         (args(ctx="262144"), []),
    "ctx256k-q8":      (args(ctx="262144", kv="q8_0"), []),
    "ctx512k-q8":      (args(ctx="524288", kv="q8_0"), []),
    "base-again":      (args(), []),
}

GEN = ("Write a C module for an STM32F4 that drives a WS2812B LED strip from TIM3 PWM with DMA: the bit timing maths, "
       "the buffer layout, the DMA half/complete callbacks for double buffering, and a function to set one pixel.")
LONG = (LAB / "runscript/InferenceLab.Gui/Profile.cs").read_text(encoding="utf-8")


def post(body, timeout=900):
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r).get("timings") or {}


def run(name):
    base, extra = VARIANTS[name]
    log_path = HERE / f"{name}.log"
    log = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(base + extra, stdout=log, stderr=subprocess.STDOUT, cwd=EXE.parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    row = {"variant": name, "extra": " ".join(extra)}
    try:
        start = time.perf_counter()
        while True:
            if proc.poll() is not None:
                raise RuntimeError(f"engine exited with {proc.returncode}")
            try:
                urllib.request.urlopen(URL + "/v1/models", timeout=3).read()
                break
            except Exception:
                if time.perf_counter() - start > 600:
                    raise RuntimeError("engine did not start")
                time.sleep(0.5)
        row["load_s"] = round(time.perf_counter() - start, 1)
        post({"messages": [{"role": "user", "content": "Write a Python function that parses a CSV line with quoted fields, "
                                                       "with a docstring and three tests."}], "max_tokens": 256})
        row["vram_mib"] = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                             capture_output=True, text=True).stdout.split()[0])
        decode = []
        for i in range(3):
            t = post({"messages": [{"role": "user", "content": GEN}], "max_tokens": 1024, "seed": 7 + i})
            decode.append(round(t.get("predicted_per_second") or 0, 1))
        t = post({"messages": [{"role": "user", "content": "Summarise this file in one sentence.\n\n" + LONG * 2}],
                  "max_tokens": 16, "chat_template_kwargs": {"enable_thinking": False}})
        row.update(decode=decode, decode_median=statistics.median(decode),
                   read_tps=round(t.get("prompt_per_second") or 0), read_tokens=t.get("prompt_n"))
    except Exception as error:
        row["error"] = str(error)[:300]
    finally:
        proc.terminate()
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
    text = log_path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if "moe cache" in line and "cache" not in row:
            row["cache"] = line.split("moe cache", 1)[1].strip()[:90]
        if "n_threads" in line and "threads" not in row:
            row["threads"] = line.split("n_threads", 1)[1].strip()[:40]
    with open(HERE / "sweep.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    time.sleep(4)


if __name__ == "__main__":
    for v in sys.argv[1:] or list(VARIANTS):
        run(v)
