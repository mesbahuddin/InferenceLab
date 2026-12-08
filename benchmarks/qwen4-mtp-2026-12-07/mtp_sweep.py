"""Strata + MTP on UD-IQ4_XS: the MTP drafter from our 4 Dec part 1 against the one from Unsloth's 7 Dec part 1
("Official Qwen4 MTP update": only blk.40 changed, see compare.log). Same engine, trunk, pack and settings; only the
qwen4_mtp path differs. Measured as ../qwen4-engines-2026-12-05/engines_sweep.py does (warm-up, three 1,024-token
answers, ~9K and ~33K prompt reads), in the order old, new, old, new, so drift shows.

Usage: python -I mtp_sweep.py        results append to engines.jsonl here
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "qwen4-engines-2026-12-05")]
import engines_sweep as S  # noqa: E402

S.HERE = HERE
(HERE / "logs").mkdir(exist_ok=True)
OLD, NEW = "strata-gguf-int8-mtp-128k", "strata-gguf-int8-mtp1207-128k"
S.CASES = {OLD: S.strata(OLD), NEW: S.strata(NEW), OLD + "-again": S.strata(OLD), NEW + "-again": S.strata(NEW)}

if __name__ == "__main__":
    for c in sys.argv[1:] or list(S.CASES):
        S.run(c)
