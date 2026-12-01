"""Give Pi's thinking levels real thinking budgets for Inkling and Bonsai (start the launcher on Default).

llama-server forks read `thinking_budget_tokens` (NInfer, used until 2026-12-01, read `thinking_budget`); both are sent.
"""
import json
import sys
from pathlib import Path

# medium was 8192 until 2026-12-01: Inkling drafts whole programs in its thinking, and a single-file app ran out at 8K.
BUDGETS = {"minimal": 64, "low": 2048, "medium": 16384, "high": 24576}
OUTPUT_LIMIT = 32768

for path in map(Path, sys.argv[1:]):
    cfg = json.loads(path.read_text(encoding="utf-8"))
    for provider in cfg["providers"].values():
        for model in provider["models"]:
            mid = model["id"]
            if mid.startswith(("Inkling", "Caveling")):
                # Off isn't possible on Inkling; minimal is sent as "low" effort (the template has no minimal).
                model["thinkingLevelMap"] = {"off": None, "minimal": "low"}
            elif mid == "bonsai-2.5-27b":
                model["thinkingLevelMap"] = {"minimal": None, "low": "medium", "medium": "medium", "high": "xhigh"}
            else:
                continue
            levels = [k for k in BUDGETS if model["thinkingLevelMap"].get(k, k) is not None]
            model["samplingParamsByThinkingLevel"] = {
                k: {"thinking_budget": BUDGETS[k], "thinking_budget_tokens": BUDGETS[k]} for k in levels}
            model["maxTokens"] = OUTPUT_LIMIT
    path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    print(f"updated {path}")
