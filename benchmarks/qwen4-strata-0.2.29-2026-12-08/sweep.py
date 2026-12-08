"""Strata 0.2.29 / engine 0.1.77 on the RTX 4070 Ti SUPER 16 GB: the engine we ran (0.1.74) against 0.1.77, with the MTP
drafter (the 1207 one, all cases) and with RadixArk's DFlash2 drafter (opt-in in 0.1.77, `--draft dflash2`, packed by
Strata's tools/dflash2_pack.py, `--draft-tap block-input`). UD-IQ4_XS, int8 K/V, 128K context; GSQ cases are added
once its file is back. Measured as ../qwen4-engines-2026-12-05/engines_sweep.py does (warm-up, three 1,024-token answers
at the model card's sampling, ~10.6K and ~29.7K prompt reads). Each case prints the desktop's VRAM before it starts.

Usage: python -I sweep.py [case ...]        results append to engines.jsonl here
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "qwen4-engines-2026-12-05")]
import engines_sweep as S  # noqa: E402

S.HERE = HERE
(HERE / "logs").mkdir(exist_ok=True)
SERVER29 = S.LAB / "downloads/strata-0.2.29/src/terminal/serve/server.py"


def case(name):
    """Configs whose cwd is the 0.2.29 terminal start on 0.2.29's serve/server.py (it knows Qwen4 DFlash2), the rest on 0.2.26's."""
    cmd = S.strata(name)
    if "strata-0.2.29" in json.loads((HERE / "configs" / f"{name}.json").read_text(encoding="utf-8"))["cwd"]:
        cmd = [str(SERVER29) if c == str(S.STRATA_SERVER) else c for c in cmd]
    return cmd


S.CASES = {p.stem: case(p.stem) for p in sorted((HERE / "configs").glob("*.json"))}

if __name__ == "__main__":
    for c in sys.argv[1:] or list(S.CASES):
        used = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
        print(f"== {c}: desktop VRAM before {used}", flush=True)
        S.run(c)
