"""Inkling 2 Mini Q4 on Unsloth llama.cpp b12827: plain vs DSpark drafter vs MoE expert cache.

Every case starts llama-server with the launcher's exact Q4 arguments (RTX 4070 Ti SUPER preset, Default thinking:
budget 64, no effort) plus the case's extra flags, then runs prose, code, and a ~15K-token code-context
request at temperature 1.0 (the model card setting the launcher relies on) and 0 (comparable to 2026-11-25).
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
EXE = LAB / "engines/unsloth-b12827-mix-034de92/llama-server.exe"
MODEL = LAB / "models/inkling-mainline/Inkling-2-Mini-UD-Q4_K_XL.gguf"
DRAFT = LAB / "models/inkling-mainline/dspark-Inkling-2-Mini-Q8_0.gguf"
PORT = 18080
URL = f"http://127.0.0.1:{PORT}"

DSPARK = ["--spec-type", "draft-dspark", "--model-draft", str(DRAFT), "--n-gpu-layers-draft", "99"]
CASES = {
    "plain": ["--spec-type", "none"],
    "moe": ["--spec-type", "none", "--moe-cache-mib", "auto"],
    "dspark3": [*DSPARK, "--spec-draft-n-max", "3"],
    "dspark3-moe": [*DSPARK, "--spec-draft-n-max", "3", "--moe-cache-mib", "auto"],
    "dspark5-moe": [*DSPARK, "--spec-draft-n-max", "5", "--moe-cache-mib", "auto"],
    "dspark2": [*DSPARK, "--spec-draft-n-max", "2"],
    "dspark3-p50": [*DSPARK, "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.5"],
    "dspark3-p75": [*DSPARK, "--spec-draft-n-max", "3", "--spec-draft-p-min", "0.75"],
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


def request(model, prompt, temperature):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 800,
            "temperature": temperature, "seed": 42, "stream": False}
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


def run(name, context):
    kv = "q4_0"
    args = [str(EXE), "--model", str(MODEL), "--alias", "Inkling-2-Mini-UD-Q4_K_XL", "--ctx-size", str(context),
            "--parallel", "1", "--fit", "on", "--fit-target", "768", "--flash-attn", "on",
            "--cache-type-k", kv, "--cache-type-v", kv, "--ubatch-size", "128", "--batch-size", "512",
            "--cache-ram", "0", "--jinja", "--reasoning-budget", "64", "--no-reasoning-preserve",
            *CASES[name], "--host", "127.0.0.1", "--port", str(PORT)]
    label = f"{name}-{context // 1024}k"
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
    proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, cwd=EXE.parent,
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
                if time.perf_counter() - start > 300:
                    raise RuntimeError("engine not ready in 300 s")
                time.sleep(1)
        result["load_s"] = round(time.perf_counter() - start, 1)
        result["gpu_ready_mib"] = gpu_used()
        print(f"READY {label} in {result['load_s']} s, n_ctx {result['n_ctx']}, GPU {result['gpu_ready_mib']} MiB", flush=True)
        for temperature in (1.0, 0.0):
            for kind, prompt in WORKLOADS.items():
                row = {"workload": kind, "temperature": temperature, **request(model, prompt, temperature)}
                result["runs"].append(row)
                acc = f" draft {row['draft_accepted']}/{row['draft_n']}" if row["draft_n"] else ""
                print(f"  {label} t={temperature} {kind}: {row['prompt_tokens']} in, {row['completion_tokens']} out, "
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
    for case in sys.argv[1:]:
        name, k = case.split(":")
        run(name, int(k) * 1024)
