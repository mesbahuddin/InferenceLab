"""Inkling 2 Mini GSQ-RCO IQ3_S through Pi: the same harness, tasks and grading as ../qwen4-pi-2026-12-05/run_pi.py
(16 LiveCodeBench problems, 11 embedded-C tasks x 2, 6 Python repositories x 2), set up for Inkling as in
../inkling-engines-2026-12-05/inkling_pi.py (provider inferencelab-128k, --thinking medium: a 16,384-token budget).

Engines (cases from sweep.py, 128K):
  unsloth-gsq-dspark   Unsloth b12827, the launcher's Inkling arguments, DSpark 3, on the GSQ file
  unsloth-gsq-q8kv     the same with q8_0 K/V
  strata-gsq           Strata 0.2.29 server + strata-inkling 0.1.73, configs/strata-gsq-128k.json
The UD-Q4_K_XL baseline (36/50 on Unsloth) is in ../inkling-engines-2026-12-05/results.jsonl.

Usage: python -I pi.py --engines unsloth-gsq-dspark[,...] [--tasks id,...]
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "qwen4-pi-2026-12-05")]     # -I leaves these off sys.path; our own files only
import run_pi as RP  # noqa: E402
import sweep as SW  # noqa: E402


def at_pi_port(cmd):
    cmd = list(cmd)
    cmd[cmd.index("--port") + 1] = str(RP.PORT)
    return cmd


RP.HERE = HERE
RP.RUNS = HERE / "runs"
# Pi's provider lists the launcher's alias; llama-server and Strata answer whatever model name is asked for.
RP.PI_MODEL = "inferencelab-128k/Inkling-2-Mini-UD-Q4_K_XL"
RP.ENGINES = {
    "unsloth-gsq-dspark": lambda: at_pi_port(SW.S.CASES["unsloth-gsq-dspark-128k"]),
    "unsloth-gsq-q8kv": lambda: at_pi_port(SW.S.CASES["unsloth-gsq-dspark-q8kv-128k"]),
    "strata-gsq": lambda: at_pi_port(SW.S.CASES["strata-gsq-128k"]),
}

_stop = RP.stop_engine


def stop_engine(proc, log):
    _stop(proc, log)
    subprocess.run(["taskkill", "/IM", "strata-inkling.exe", "/F"], capture_output=True)


RP.stop_engine = stop_engine

if __name__ == "__main__":
    RP.main()
