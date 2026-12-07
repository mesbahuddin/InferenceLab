"""Qwen4-35B-A3B GSQ-RCO IQ3_XXS (ISTA DASLab, 3.25 bpw, 14.0 GB on the GPU) on llama.cpp, RTX 4070 Ti SUPER 16 GB.

The same measurement as ../qwen4-engines-2026-12-05/engines_sweep.py (imported): warm-up, three 1,024-token answers,
then ~9K and ~33K prompt reads. The GSQ file's second part (the n-gram table) is our UD-IQ4_XS shard 2, linked as
Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00002-of-00002.gguf (a hard link, no copy); see NOTES.md for the check that it fits.

  gsq-unsloth-128k     the launcher's engine (Unsloth b12966), --moe-cache-mib auto (nothing should be left to cache)
  gsq-mainline-128k    llama.cpp b13004, all layers on the GPU
  gsq-mainline-128k-mtp3   the same with the file's MTP layer as the drafter, 3 tokens
  unsloth-128k-iq4xs   the UD-IQ4_XS baseline on the launcher's engine, again today

Usage: python -I gsq_sweep.py [case ...]      results append to engines.jsonl here
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "qwen4-engines-2026-12-05")]      # -I leaves it off sys.path; our own files only
import engines_sweep as S  # noqa: E402

S.HERE = HERE
(HERE / "logs").mkdir(exist_ok=True)
GSQ = S.LAB / "models/qwen4/GSQ-RCO-IQ3_XXS/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf"
U, M = "unsloth-b12966-mix-e49c75f", "llama-b13004-cuda13.5"


def gsq(exe, ctx, cache=None, mtp=0):
    cmd = S.llama(exe, ctx, cache, mtp)
    cmd[cmd.index("--model") + 1] = str(GSQ)
    i = cmd.index("--mmproj")                        # the GSQ release has no vision part; the baseline keeps its mmproj
    del cmd[i:i + 2]
    return cmd


def iq4xs_no_mmproj(exe, ctx, cache):
    cmd = S.llama(exe, ctx, cache)
    i = cmd.index("--mmproj")
    del cmd[i:i + 2]
    return cmd


def all_gpu(exe, ctx, kv="q8_0"):
    """Everything on the card: no fit, -ngl 99, a smaller K/V cache (f16 at 128K leaves experts in host RAM)."""
    cmd = gsq(exe, ctx)
    i = cmd.index("--fit")
    del cmd[i:i + 4]                                  # --fit on --fit-target 768
    for k in ("--cache-type-k", "--cache-type-v"):
        cmd[cmd.index(k) + 1] = kv
    return cmd + ["--n-gpu-layers", "99"]


S.CASES = {
    "gsq-mainline-128k-q8kv-gpu": all_gpu(M, 131072),
    "gsq-unsloth-128k-q8kv-gpu": all_gpu(U, 131072),
    "gsq-unsloth-128k": gsq(U, 131072, "auto"),
    "gsq-mainline-128k": gsq(M, 131072),
    "gsq-mainline-128k-mtp3": gsq(M, 131072, mtp=3),
    "unsloth-128k-iq4xs": iq4xs_no_mmproj(U, 131072, "auto"),
}

def strata(case, here=True):
    cmd = S.strata(case)                              # S.HERE is this folder, so S.strata points --config here
    if not here:                                      # the 5 Dec configs (UD-IQ4_XS baseline)
        cmd[cmd.index("--config") + 1] = str(HERE.parent / "qwen4-engines-2026-12-05" / "configs" / f"{case}.json")
    return cmd


S.CASES.update({
    "strata-gsq-int8-128k": strata("strata-gsq-int8-128k"),
    "strata-gsq-int8-mtp-128k": strata("strata-gsq-int8-mtp-128k"),
    # the six 2-bit down projections rewritten as Q8_0 (gsq_q8down.py), on the released engine
    "strata-gsq8d-int8-128k": strata("strata-gsq8d-int8-128k"),
    "strata-gsq8d-int8-mtp-128k": strata("strata-gsq8d-int8-mtp-128k"),
    # the file as published, on engine 0.1.74 + Niko1221/Strata#7896 built here (build/strata-engine-0.1.74-pr7896)
    "strata-gsqpr-int8-128k": strata("strata-gsqpr-int8-128k"),
    "strata-gsqpr-int8-mtp-128k": strata("strata-gsqpr-int8-mtp-128k"),
    "strata-iq4xs-int8-mtp-128k": strata("strata-gguf-int8-mtp-128k", here=False),     # the UD-IQ4_XS baseline, again today
})

if __name__ == "__main__":
    for c in sys.argv[1:] or list(S.CASES):
        S.run(c)
