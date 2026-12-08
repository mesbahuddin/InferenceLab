"""Prepares ISTA's GSQ-RCO IQ3_XXS as published (rev 44ffdcf, 7 Dec, with the new MTP layer) for Strata's qwen4exp engine,
the way ../qwen4-engines-2026-12-05/strata_prep.py does for UD-IQ4_XS (imported; only the paths change). Engine 0.1.77
includes Niko1221/Strata#7896 (IQ2 types in the down-projection kernels), so the file needs no Q8_0 rewrite.

Part 2 of the GSQ file is only the n-gram table, identical to our UD-IQ4_XS part 2, so the model folder holds hard links.
The MTP drafter is the shared mtp-rt-UD-IQ4_XS-1207 (as for the 6-7 Dec GSQ runs; a draft is always checked by the main
model, so the drafter changes speed only). Writes configs gsq-* here, one per engine/drafter case.

Usage: <strata python> -I gsq_prep.py
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "qwen4-engines-2026-12-05")]
import strata_prep as P  # noqa: E402

DL = P.LAB / "downloads" / "gsq-rco-qwen4" / "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
GSQ = P.Q / "GSQ-RCO-IQ3_XXS-1208"
P.SHARD1 = GSQ / DL.name
P.SHARD2 = GSQ / "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf"
P.TRUNK = P.OUT / "trunk40-GSQ-IQ3_XXS-1208.gguf"
P.PACK = P.OUT / "pack-GSQ-IQ3_XXS-1208"
P.MTP_GGUF = P.OUT / "mtp-rt-UD-IQ4_XS-1207"


def links():
    GSQ.mkdir(parents=True, exist_ok=True)
    for dst, src in ((P.SHARD1, DL), (P.SHARD2, P.Q / "UD-IQ4_XS" / "Qwen4-35B-A3B-UD-IQ4_XS-00002-of-00002.gguf")):
        if not dst.exists():
            os.link(src, dst)


def configs():
    swap = {str(P.OUT / "pack-UD-IQ4_XS"): str(P.PACK), str(P.OUT / "trunk40-UD-IQ4_XS.gguf"): str(P.TRUNK)}
    for base in ("s077-iq4xs-mtp", "s077-iq4xs-df2"):
        cfg = json.loads((HERE / "configs" / f"{base}.json").read_text(encoding="utf-8"))
        name = base.replace("iq4xs", "gsq")
        cfg["args"] = [swap.get(a, a) for a in cfg["args"]]
        cfg["tokenizer"] = cfg["tokenizer"].replace(str(P.OUT / "pack-UD-IQ4_XS"), str(P.PACK))
        cfg["log"] = str(HERE / "logs" / f"{name}.engine.log")
        (HERE / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    links()
    P.prep()
    configs()
