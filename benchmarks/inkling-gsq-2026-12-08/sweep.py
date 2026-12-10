"""Inkling 2 Mini GSQ-RCO IQ3_S (ISTA-DASLab, revision f0da109, 11.43 GB: 10.5 GB on the GPU) against the launcher's
UD-Q4_K_XL, RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5.

  unsloth-q4-dspark-128k   the launcher's Inkling profile today (Unsloth b12827, UD-Q4_K_XL, q4_0 KV, DSpark 3)
  unsloth-gsq-dspark-128k  the same arguments on the GSQ file
  unsloth-gsq-plain-128k   GSQ without the drafter
  unsloth-gsq-dspark-q8kv-128k  GSQ with q8_0 K/V (the model leaves room on the card)
  strata-gsq-128k          Strata 0.2.29 server + strata-inkling 0.1.73 on the GSQ file, K/V on the card

Same measurement as ../inkling-engines-2026-12-05/inkling_sweep.py, which this imports: three 1,024-token answers at
temperature 1.0, then a ~12K and a ~36K prompt read.
Usage: python -I sweep.py [case ...]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "inkling-engines-2026-12-05")]     # -I leaves it off sys.path; our own files only
import inkling_sweep as S  # noqa: E402

LAB = S.LAB
INK = LAB / "models/inkling-mainline"
GSQ = LAB / "models/inkling-gsq/Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf"
SERVER29 = LAB / "engines/strata-terminal-0.2.29/serve/server.py"
S.HERE = HERE
(HERE / "logs").mkdir(exist_ok=True)


def llama(model, dspark, kv="q4_0", ctx=131072):
    cmd = S.llama(ctx, dspark)
    cmd[cmd.index("--model") + 1] = str(model)
    cmd[cmd.index("--cache-type-k") + 1] = kv
    cmd[cmd.index("--cache-type-v") + 1] = kv
    return cmd


def strata(config):
    cmd = S.strata(config)
    cmd[cmd.index(str(S.STRATA_SERVER))] = str(SERVER29)
    cmd[cmd.index("--config") + 1] = str(HERE / "configs" / f"{config}.json")
    return cmd


S.CASES = {
    "unsloth-q4-dspark-128k": llama(INK / "Inkling-2-Mini-UD-Q4_K_XL.gguf", True),
    "unsloth-gsq-dspark-128k": llama(GSQ, True),
    "unsloth-gsq-plain-128k": llama(GSQ, False),
    "unsloth-gsq-dspark-q8kv-128k": llama(GSQ, True, "q8_0"),
    "strata-gsq-128k": strata("strata-gsq-128k"),
}

if __name__ == "__main__":
    for c in sys.argv[1:] or list(S.CASES):
        S.run(c)
