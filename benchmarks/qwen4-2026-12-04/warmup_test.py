"""Qwen4 cold-start test: does a warm-up request after load make the first real request run at full speed?

A run on 2026-12-04 (launcher, Pi) showed the first request after load reading its 496-token prompt at 26 tok/s and
decoding at ~30 tok/s rising to ~85 over 30 s, while the engine's RAM grew from 3.6 to 19 GB: the routed experts and
engram are read from the SSD on first use. For each warm-up variant this script empties the file cache (by reading the
58 GB Gyro-S file), starts the engine with the launcher's Qwen4 arguments, times the warm-up, then sends a real
request (~500-token prompt, Default thinking, 1,500 tokens) and reports its prompt reading and decode speeds.

Usage: python warmup_test.py <variant> [...]   variants: none, hi, code, code512, pre, preall, pre+hi, gen256, gen512 (pre* first read
    the model shard, or both shards, sequentially into the file cache)
"""
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
LAB = OUT.parent.parent
EXE = LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe"
Q = LAB / "models/qwen4"
EVICT = LAB / "models/gyro-Gyro-S/Qwen3.8-Flash-Next-Gyro-S-TQ1_0.gguf"
PORT = 18080
URL = f"http://127.0.0.1:{PORT}"
ARGS = [str(EXE), "--model", str(Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"),
        "--mmproj", str(Q / "mmproj-BF16.gguf"), "--alias", "qwen4-35b-a3b", "--ctx-size", "65536", "--parallel", "1",
        "--fit", "on", "--fit-target", "768", "--moe-cache-mib", "auto", "--flash-attn", "on",
        "--cache-type-k", "f16", "--cache-type-v", "f16", "--cache-ram", "0", "--jinja",
        "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--min-p", "0", "--spec-type", "none",
        "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(PORT)]

CODE = (LAB / "runscript/InferenceLab.Gui/EngineStats.cs").read_text(encoding="utf-8")
WARMUPS = {
    "none": None,
    "hi": ("Say hi.", 16),
    # A mixed code-and-prose prompt routes its tokens through most experts; a short answer touches the decode path.
    "code": ("Review this C# file in two sentences.\n\n" + CODE, 64),
    "pre": None,
    "preall": None,
    "pre+hi": ("Say hi.", 16),
    # A short prompt with a long answer: decoding routes each token through 8 of 256 experts per layer.
    "gen256": ("Write a Python function that parses a CSV line with quoted fields, with a docstring and three tests.", 256),
    "gen512": ("Write a Python function that parses a CSV line with quoted fields, with a docstring and three tests.", 512),
    "code512": ("Review this C# file, then rewrite its LlamaAsync method.\n\n" + CODE, 512),
}
REAL = ("You are a coding agent. The user wants a small command-line tool.\n\n"
        "Write a Python script that watches a folder for new .csv files, validates that each has the columns "
        "id, name, price and quantity, writes the valid rows to a SQLite table with an upsert on id, moves bad files "
        "to a rejected folder with a .reason.txt beside them, and logs a one-line summary per file. Use only the "
        "standard library, handle files that are still being written, and include a short usage section. ") * 3


def post(body, timeout=900):
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        obj = json.load(r)
    return time.perf_counter() - start, obj.get("timings") or {}


def run(variant):
    t = time.perf_counter()
    with open(EVICT, "rb") as f:
        while f.read(64 << 20):
            pass
    evict_s = time.perf_counter() - t
    prefetch_s = None
    if variant.startswith("pre"):
        # Read the model shard(s) sequentially so the engine's on-demand reads come from the file cache.
        t = time.perf_counter()
        files = [Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf"]
        if variant.startswith("preall"):
            files.append(Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf")
        for path in files:
            with open(path, "rb") as f:
                while f.read(64 << 20):
                    pass
        prefetch_s = round(time.perf_counter() - t, 1)
    log_path = OUT / f"warmup-{variant}.log"
    log = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen(ARGS, stdout=log, stderr=subprocess.STDOUT, cwd=EXE.parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    row = {"variant": variant, "evict_s": round(evict_s, 1), "prefetch_s": prefetch_s}
    try:
        start = time.perf_counter()
        while True:
            if proc.poll() is not None:
                raise RuntimeError(f"engine exited with {proc.returncode}")
            try:
                urllib.request.urlopen(URL + "/v1/models", timeout=3).read()
                break
            except Exception:
                time.sleep(0.5)
        row["load_s"] = round(time.perf_counter() - start, 1)
        warm = WARMUPS.get(variant)
        if warm:
            wall, timings = post({"messages": [{"role": "user", "content": warm[0]}], "max_tokens": warm[1]})
            row.update(warm_s=round(wall, 1), warm_prompt=timings.get("prompt_n"), warm_gen=timings.get("predicted_n"))
        wall, timings = post({"messages": [{"role": "user", "content": REAL}], "max_tokens": 1500, "seed": 42})
        row.update(real_s=round(wall, 1), prompt=timings.get("prompt_n"), prefill_tps=round(timings.get("prompt_per_second") or 0, 1),
                   decode_tps=round(timings.get("predicted_per_second") or 0, 1), gen=timings.get("predicted_n"))
    except Exception as error:
        row["error"] = str(error)
    finally:
        proc.terminate()
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.kill()
        log.close()
    # The real request's first 3-second decode windows show how fast it reached full speed.
    text = log_path.read_text(encoding="utf-8", errors="replace").split("processing task")[-1]
    row["first_windows"] = [float(w) for w in re.findall(r"tg_3s =\s*([\d.]+)", text)[:5]]
    with open(OUT / "warmup.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    time.sleep(4)


if __name__ == "__main__":
    for v in sys.argv[1:]:
        run(v)
