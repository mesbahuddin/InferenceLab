"""Send one real request through the launcher's 8080 pass-through and print its speeds (used by test-warmup-launcher.ps1)."""
import json
import time
import urllib.request

PROMPT = ("You are a coding agent. The user wants a small command-line tool.\n\n"
          "Write a Python script that watches a folder for new .csv files, validates that each has the columns "
          "id, name, price and quantity, writes the valid rows to a SQLite table with an upsert on id, moves bad files "
          "to a rejected folder with a .reason.txt beside them, and logs a one-line summary per file. Use only the "
          "standard library, handle files that are still being written, and include a short usage section. ") * 3
body = json.dumps({"model": "qwen4-35b-a3b", "messages": [{"role": "user", "content": PROMPT}],
                   "max_tokens": 1500, "seed": 42}).encode()
start = time.perf_counter()
req = urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", body, {"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=600) as r:
    t = json.load(r)["timings"]
print(f"first request: {time.perf_counter() - start:.1f} s, prompt {t['prompt_n']} at {t['prompt_per_second']:.0f} tok/s, "
      f"{t['predicted_n']} out at {t['predicted_per_second']:.1f} tok/s")
