"""Qwen4 35B-A3B vs Caveling 2 Mini Q4 vs Gyro-S through the launcher's 8080 pass-through (2026-12-04).

The launcher must already be running the model on Default thinking. Each request uses Pi's "medium" settings
(reasoning_effort medium, a 16,384-token thinking budget, 32,768 output tokens); sampling is left to each profile's
model-card defaults. Only the two short coding prompts run (the falling-sand prompt takes too long per model).
Usage: python run_compare.py <label> <model id> [repeats]
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
LAB = OUT.parent.parent
URL = "http://127.0.0.1:8080"

PROMPTS = {
    "lru": "Write a complete Python module that implements a thread-safe LRU cache class with get, put, per-entry TTL expiry, "
           "and a stats() method, followed by a unittest test class covering eviction, expiry, and concurrency. Output only the code.",
    "bug": "This Python function should return the length of the longest substring without repeating characters, but it is "
           "wrong for some inputs. Find the bug, explain it in two sentences, and give the corrected function.\n\n"
           "def longest(s):\n    seen = {}\n    start = best = 0\n    for i, c in enumerate(s):\n        if c in seen:\n"
           "            start = seen[c] + 1\n        seen[c] = i\n        best = max(best, i - start + 1)\n    return best\n",
    }


def post(path, body, timeout):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def count_tokens(text):
    if not text:
        return 0
    try:
        return len(post("/tokenize", {"content": text}, 60)["tokens"])
    except Exception:
        return None


def run(label, model, repeats):
    for n in range(repeats):
        for name, prompt in PROMPTS.items():
            body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 32768, "seed": 42 + n, "stream": False,
                    # Qwen4's levels are xhigh/high/low/off; Pi maps its "medium" to "high" (a "medium" request gets HTTP 400).
                    "reasoning_effort": "high" if label == "qwen4" else "medium", "thinking_budget": 16384, "thinking_budget_tokens": 16384}
            start = time.perf_counter()
            obj = post("/v1/chat/completions", body, 3600)
            wall = time.perf_counter() - start
            msg = obj["choices"][0]["message"]
            reasoning, answer = msg.get("reasoning_content") or "", msg.get("content") or ""
            t = obj.get("timings") or {}
            row = {"label": label, "model": model, "prompt": name, "repeat": n, "wall_s": round(wall, 1),
                   "completion_tokens": t.get("predicted_n") or obj.get("usage", {}).get("completion_tokens"),
                   "reasoning_tokens": count_tokens(reasoning), "answer_tokens": count_tokens(answer),
                   "decode_tps": round(t.get("predicted_per_second") or 0, 1) or None, "prefill_tps": round(t.get("prompt_per_second") or 0, 1),
                   "draft_n": t.get("draft_n"), "draft_accepted": t.get("draft_n_accepted"),
                   "finish": obj["choices"][0].get("finish_reason")}
            (OUT / "answers").mkdir(exist_ok=True)
            (OUT / "answers" / f"{label}-{name}-{n}.md").write_text(
                f"<!-- thinking -->\n{reasoning}\n\n<!-- answer -->\n{answer}\n", encoding="utf-8")
            with open(OUT / "compare.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
            print(f"{label} {name}#{n}: {row['wall_s']} s, {row['completion_tokens']} out "
                  f"(thinking {row['reasoning_tokens']}, answer {row['answer_tokens']}), {row['decode_tps']} tok/s, "
                  f"draft {row['draft_accepted']}/{row['draft_n']}, {row['finish']}", flush=True)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)
