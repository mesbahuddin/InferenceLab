"""Qwen4-35B-A3B speed sweep on llama.cpp (2026-12-04, phase 1).

Each case starts llama-server with the profile-style base arguments (fit with a 768 MiB margin, flash attention,
one slot, Jinja, the model card's thinking-mode sampling) plus the case's flags, then runs prose, code and a
~15K-token code-context request at temperature 1.0 with 800 output tokens, the same workloads as the Inkling Q4
sweep. Results go to results.jsonl; each case's engine log to <label>.log.

Usage: python run_qwen4.py <engine>:<quant>:<case>:<ctx K> [...]
  engine  unsloth | mainline
  quant   iq4xs | q4kxl
  case    a key of CASES, or several joined with '+', e.g. moe+mtp2
"""
import json
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
LAB = OUT.parent.parent
ENGINES = {
    "unsloth": LAB / "engines/unsloth-b12966-mix-e49c75f/llama-server.exe",
    "mainline": LAB / "engines/llama-b12977-cuda13.5/llama-server.exe",
}
Q = LAB / "models/qwen4"
QUANTS = {
    "iq4xs": Q / "UD-IQ4_XS/Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf",
    "q4kxl": Q / "UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf",
}
PORT = 18080
URL = f"http://127.0.0.1:{PORT}"

CASES = {
    "plain": ["--spec-type", "none"],
    "moe": ["--moe-cache-mib", "auto"],
    "mtp1": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "1"],
    "mtp2": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "2"],
    "mtp3": ["--spec-type", "draft-mtp", "--spec-draft-n-max", "3"],
    "ram": ["--lazy-mode", "off"],          # engram read fully into RAM instead of on demand from the SSD
    "kvq8": ["--cache-type-k", "q8_0", "--cache-type-v", "q8_0"],
    "kvq4": ["--cache-type-k", "q4_0", "--cache-type-v", "q4_0"],
    # Unsloth's guide pins the engram to the CPU this way, but any -ot makes --fit abort (13 tok/s, VRAM overflow).
    "otcpu": ["-ot", "per_layer_token_embd=CPU"],
    "mmgpu": ["--mmproj", str(Q / "mmproj-BF16.gguf")],
    "mmcpu": ["--mmproj", str(Q / "mmproj-BF16.gguf"), "--no-mmproj-offload"],
    "moe10g": ["--moe-cache-mib", "9984"],   # mainline has no "auto"; 9984 is what Unsloth's auto picked at 64K
    "moe8g": ["--moe-cache-mib", "8192"],
    "cpu25": ["--moe-cache-cpu-share", "0.25"],  # share of MoE cache misses the CPU computes instead of copying
    "cpu50": ["--moe-cache-cpu-share", "0.5"],
}

SOURCE = "\n\n".join(f"// File: {p.name}\n{p.read_text(encoding='utf-8')}"
                     for p in sorted((LAB / "runscript/InferenceLab.Gui").glob("*.cs")))
WORKLOADS = {
    "prose": "Write a vivid 450-word short story about a lighthouse keeper who receives a letter from the sea. Use plain prose, no headings.",
    "code": "Write a complete Python module that implements a thread-safe LRU cache class with get, put, per-entry TTL expiry, "
            "and a stats() method, followed by a unittest test class covering eviction, expiry, and concurrency. Output only the code.",
    "long": "Here is the C# source of a WPF launcher.\n\n" + SOURCE +
            "\n\nWrite a new C# method for EngineSession that restarts the running engine with a different context size, "
            "reusing the existing classes. Output the method with brief comments.",
}


def gpu_used():
    out = subprocess.check_output(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], text=True)
    return int(out.split()[0])


def get(path, timeout=5):
    with urllib.request.urlopen(URL + path, timeout=timeout) as r:
        return json.load(r)


def request(model, prompt):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 800,
            "temperature": 1.0, "top_p": 0.95, "top_k": 20, "min_p": 0.0, "seed": 42, "stream": False}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=900) as r:
        obj = json.load(r)
    t = obj.get("timings") or {}
    return {"wall_s": round(time.perf_counter() - start, 2), "prompt_tokens": t.get("prompt_n"),
            "completion_tokens": t.get("predicted_n"), "prefill_tps": round(t.get("prompt_per_second") or 0, 1),
            "decode_tps": round(t.get("predicted_per_second") or 0, 2), "draft_n": t.get("draft_n"),
            "draft_accepted": t.get("draft_n_accepted"), "finish": obj["choices"][0].get("finish_reason")}


def run(engine, quant, case, context):
    exe = ENGINES[engine]
    extra = [a for c in case.split("+") for a in CASES[c]]
    if not any(a == "--spec-type" for a in extra):
        extra = ["--spec-type", "none", *extra]
    if not any(a == "--cache-type-k" for a in extra):
        extra = [*extra, "--cache-type-k", "f16", "--cache-type-v", "f16"]
    args = [str(exe), "--model", str(QUANTS[quant]), "--alias", "qwen4-35b-a3b", "--ctx-size", str(context),
            "--parallel", "1", "--fit", "on", "--fit-target", "768", "--flash-attn", "on",
            "--cache-ram", "0", "--jinja", "--no-reasoning-preserve",
            *extra, "--host", "127.0.0.1", "--port", str(PORT)]
    label = f"{engine}-{quant}-{case}-{context // 1024}k"
    result = {"case": label, "args": args[1:], "gpu_idle_mib": gpu_used(), "runs": []}
    samples, done = [], threading.Event()

    def sample():
        while not done.is_set():
            try:
                samples.append(gpu_used())
            except Exception:
                pass
            done.wait(1)

    log = open(OUT / f"{label}.log", "w", encoding="utf-8")
    proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=exe.parent,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    threading.Thread(target=sample, daemon=True).start()
    try:
        start = time.perf_counter()
        while True:
            if proc.poll() is not None:
                raise RuntimeError(f"engine exited with {proc.returncode}")
            try:
                model = get("/v1/models")["data"][0]["id"]
                result["n_ctx"] = get("/props")["default_generation_settings"]["n_ctx"]
                break
            except Exception:
                if time.perf_counter() - start > 600:
                    raise RuntimeError("engine not ready in 600 s")
                time.sleep(1)
        result["load_s"] = round(time.perf_counter() - start, 1)
        result["gpu_ready_mib"] = gpu_used()
        print(f"READY {label} in {result['load_s']} s, n_ctx {result['n_ctx']}, GPU {result['gpu_ready_mib']} MiB", flush=True)
        request(model, "Say hi.")  # warm-up, not recorded
        for kind, prompt in WORKLOADS.items():
            row = {"workload": kind, **request(model, prompt)}
            result["runs"].append(row)
            acc = f" draft {row['draft_accepted']}/{row['draft_n']}" if row["draft_n"] else ""
            print(f"  {label} {kind}: {row['prompt_tokens']} in, {row['completion_tokens']} out, "
                  f"prefill {row['prefill_tps']}, decode {row['decode_tps']} tok/s{acc}", flush=True)
    except Exception as error:
        result["error"] = str(error)
        print(f"ERROR {label}: {error}", flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(30)
        except subprocess.TimeoutExpired:
            proc.kill()
        done.set()
        log.close()
        result["gpu_peak_mib"] = max(samples, default=None)
        with open(OUT / "results.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(result) + "\n")
        time.sleep(4)
        print(f"DONE {label}; peak GPU {result['gpu_peak_mib']} MiB", flush=True)


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        engine, quant, case, k = spec.split(":")
        run(engine, quant, case, int(k) * 1024)
