"""Prepares the GSQ-RCO IQ3_XXS GGUF (as rewritten by gsq_q8down.py, so the engine has kernels for every layer) for Strata 0.2.26's qwen4exp engine (strata.exe), the way
../qwen4-engines-2026-12-05/strata_prep.py does for UD-IQ4_XS (imported; only the paths change), and writes
configs/strata-gsq-int8-mtp-128k.json and configs/strata-gsq-int8-128k.json here.

Shared with the UD-IQ4_XS setup: the tokenizer, the uniform expert profile, the n-gram table (our UD-IQ4_XS shard 2)
and the MTP drafter (mtp-rt-UD-IQ4_XS, built from blk.40 of the UD file: a draft is always checked by the main model,
so the drafter changes speed only).

Usage: <strata python> gsq_strata_prep.py      (Strata's bundled Python, which has numpy and gguf)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "qwen4-engines-2026-12-05")]
import strata_prep as P  # noqa: E402

GSQ = P.Q / "GSQ-RCO-IQ3_XXS-q8down"                # gsq_q8down.py: the six 2-bit down projections as Q8_0
P.SHARD1 = GSQ / "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
P.SHARD2 = GSQ / "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf"      # hard link to the UD-IQ4_XS shard 2
P.TRUNK = P.OUT / "trunk40-GSQ-q8down.gguf"
P.PACK = P.OUT / "pack-GSQ-q8down"


def configs():
    base = json.loads((P.HERE / "configs" / "strata-gguf-int8-mtp-128k.json").read_text(encoding="utf-8"))
    swap = {str(P.OUT / "pack-UD-IQ4_XS"): str(P.PACK), str(P.OUT / "trunk40-UD-IQ4_XS.gguf"): str(P.TRUNK)}
    (HERE / "configs").mkdir(exist_ok=True)
    for name, mtp in (("strata-gsq8d-int8-mtp-128k", True), ("strata-gsq8d-int8-128k", False)):
        cfg = json.loads(json.dumps(base))
        cfg["args"] = [swap.get(a, a) for a in cfg["args"]]
        cfg["tokenizer"] = cfg["tokenizer"].replace(str(P.OUT / "pack-UD-IQ4_XS"), str(P.PACK))
        cfg["log"] = str(HERE / "logs" / f"{name}.engine.log")
        if not mtp:
            for k in [k for k in cfg if k.startswith("qwen4_mtp")]:
                del cfg[k]
        (HERE / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1), encoding="utf-8")
        print("wrote", name)


if __name__ == "__main__":
    P.prep()
    configs()
