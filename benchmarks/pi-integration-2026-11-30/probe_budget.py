"""Which per-request fields raise Inkling's thinking budget past the launcher's Default (64 tokens)?

Starts each Inkling engine with the launcher's Default arguments, then sends the same prompt with candidate fields
and reports how much reasoning came back.
"""
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
PORT = 18080
URL = f"http://127.0.0.1:{PORT}"
NINFER = LAB / "engines/ninfer-2026-11-30.1/ninfer-windows-x64-cuda13.4-sm75-80-86-89-120a-ea419b06f8ac/ninfer-serve.exe"
UNSLOTH = LAB / "engines/unsloth-b12827-mix-034de92/llama-server.exe"
ENGINES = {
    "q3": [str(NINFER), str(LAB / "models/ninfer/Inkling-2-Mini-UD-Q3_K_XL-ninfer-v3.ninfer"), "--max-context", "65536",
           "--kv-capacity", "65536", "--kv-dtype", "mxfp8", "--default-thinking-budget", "64", "--expert-residency", "host",
           "--prefill-chunk", "512", "--host-cache-mib", "512", "--spec", "dspark", "--host", "127.0.0.1", "--port", str(PORT)],
    "q4": [str(UNSLOTH), "--model", str(LAB / "models/inkling-mainline/Inkling-2-Mini-UD-Q4_K_XL.gguf"), "--alias", "q4",
           "--ctx-size", "65536", "--parallel", "1", "--fit", "on", "--fit-target", "768", "--flash-attn", "on",
           "--cache-type-k", "q4_0", "--cache-type-v", "q4_0", "--ubatch-size", "128", "--batch-size", "512",
           "--cache-ram", "0", "--jinja", "--reasoning-budget", "64", "--no-reasoning-preserve",
           "--host", "127.0.0.1", "--port", str(PORT)],
}
PROMPT = ("How many ordered triples (a, b, c) of positive integers satisfy a*b*c = 2^6 * 3^4 * 5^2 with a <= b <= c? "
          "Work it out carefully and give the final number.")
CANDIDATES = {
    "none": {},
    "effort_high": {"reasoning_effort": "high"},
    "thinking_budget_tokens": {"thinking_budget_tokens": 4000},
    "reasoning_budget_tokens": {"reasoning_budget_tokens": 4000},
    "thinking_budget": {"thinking_budget": 4000},
    "reasoning_budget": {"reasoning_budget": 4000},
    "max_thinking_tokens": {"max_thinking_tokens": 4000},
    "thinking_obj": {"thinking": {"type": "enabled", "budget_tokens": 4000}},
    "reasoning_obj": {"reasoning": {"max_tokens": 4000}},
    "kwargs": {"chat_template_kwargs": {"thinking_budget": 4000}},
}


def call(model, extra):
    body = {"model": model, "messages": [{"role": "user", "content": PROMPT}], "max_tokens": 6000, "seed": 7,
            "stream": False, **extra}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            obj = json.load(r)
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code} {e.read(200).decode(errors='replace')}"
    m = obj["choices"][0]["message"]
    think = (m.get("reasoning_content") or "") + (m.get("reasoning") or "")
    u = obj.get("usage") or {}
    return (f"{time.perf_counter() - start:5.1f}s completion={u.get('completion_tokens')} "
            f"reasoning_tokens={(u.get('completion_tokens_details') or {}).get('reasoning_tokens')} "
            f"reasoningChars={len(think)} finish={obj['choices'][0].get('finish_reason')}")


for name in sys.argv[1:]:
    proc = subprocess.Popen(ENGINES[name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    try:
        for _ in range(300):
            try:
                with urllib.request.urlopen(URL + "/v1/models", timeout=3) as r:
                    model = json.load(r)["data"][0]["id"]
                break
            except Exception:
                time.sleep(1)
        print(f"== {name} ({model})", flush=True)
        for label, extra in CANDIDATES.items():
            print(f"  {label:24} {call(model, extra)}", flush=True)
    finally:
        proc.terminate()
        proc.wait(60)
        time.sleep(4)
