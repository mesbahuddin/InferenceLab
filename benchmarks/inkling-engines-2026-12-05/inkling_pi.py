"""Inkling 2 Mini UD-Q4_K_XL accuracy through Pi: the launcher's engine against Strata 0.2.26 + strata-inkling 0.1.73.

The same harness, tasks and grading as ../qwen4-pi-2026-12-05/run_pi.py (16 LiveCodeBench problems, 11 embedded-C tasks x 2,
6 Python repositories x 2), which this imports and points at Inkling:

  unsloth  Unsloth llama.cpp b12827 with the launcher's Inkling Q4 arguments at 128K on the 4070 Ti SUPER: q4_0 KV,
           ubatch 128, reasoning budget message, DSpark drafter 3 tokens
  strata   Strata 0.2.26 server + strata-inkling 0.1.73, configs/strata-128k.json (planner's expert split, fp8 KV, no drafter)

Pi uses provider inferencelab-128k, model Inkling-2-Mini-UD-Q4_K_XL, --thinking medium (Pi sends a 16384-token
thinking budget for Inkling). Results in results.jsonl and runs/ here; analyse with
  python -I ../qwen4-pi-2026-12-05/analyze.py results.jsonl   (if it takes a path) or read results.jsonl directly.

Usage: python -I inkling_pi.py [--engines unsloth,strata] [--tasks id,...]
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent.parent
sys.path[:0] = [str(HERE.parent / "qwen4-pi-2026-12-05")]     # -I leaves it off sys.path; our own files only
import run_pi as RP  # noqa: E402

INK = LAB / "models/inkling-mainline"
RP.HERE = HERE
RP.RUNS = HERE / "runs"
RP.PI_MODEL = "inferencelab-128k/Inkling-2-Mini-UD-Q4_K_XL"


def unsloth_cmd():
    # Profile.cs for inkling-q4, Default thinking, 128K, the 4070 Ti SUPER's systems.json values (DSpark 3)
    return [str(LAB / "engines/unsloth-b12827-mix-034de92/llama-server.exe"), "--model", str(INK / "Inkling-2-Mini-UD-Q4_K_XL.gguf"),
            "--alias", "Inkling-2-Mini-UD-Q4_K_XL", "--ctx-size", "131072", "--parallel", "1", "--fit", "on", "--fit-target", "768",
            "--flash-attn", "on", "--cache-type-k", "q4_0", "--cache-type-v", "q4_0", "--ubatch-size", "128", "--batch-size", "512",
            "--cache-ram", "0", "--jinja", "--reasoning-budget", "64", "--reasoning-budget-message",
            "I have finished planning. Now I will write the complete response and tool calls.",
            "--spec-type", "draft-dspark", "--model-draft", str(INK / "dspark-Inkling-2-Mini-Q8_0.gguf"), "--n-gpu-layers-draft", "99",
            "--spec-draft-n-max", "3", "--no-reasoning-preserve", "--host", "127.0.0.1", "--port", str(RP.PORT)]


def strata_cmd(config="strata-128k"):
    return [str(RP.STRATA_PY), "-u", str(LAB / "engines/strata-terminal-0.2.26/serve/server.py"), "--engine", "strata",
            "--config", str(HERE / "configs" / f"{config}.json"), "--parallel", "1", "--shutdown-timeout", "3",
            "--host", "127.0.0.1", "--port", str(RP.PORT)]


RP.ENGINES = {"unsloth": unsloth_cmd, "strata": strata_cmd,
              "strata-kvcard": lambda: strata_cmd("strata-128k-kvcard")}   # K/V on the card: --kv-offload off

_stop = RP.stop_engine


def stop_engine(proc, log):
    _stop(proc, log)
    subprocess.run(["taskkill", "/IM", "strata-inkling.exe", "/F"], capture_output=True)


RP.stop_engine = stop_engine

if __name__ == "__main__":
    if "--engines" not in sys.argv:
        sys.argv[1:1] = ["--engines", "unsloth,strata"]
    if "--list" not in sys.argv and "strata-inkling.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout.lower():
        sys.exit("strata-inkling.exe is already running: close it first")
    RP.main()
