# Qwen4 MTP update (1207): old vs new drafter on Strata + MTP (2026-12-08)

## What changed upstream

- Qwen/Qwen4-35B-A3B commit e45bb952 "Update MTP weights (1207)", 7 Dec 2026.
- unsloth/Qwen4-35B-A3B-GGUF commit 400b9113 "Official Qwen4 MTP update": UD-IQ4_XS part 1 replaced at the
  same size (20,516,282,464 bytes, sha256 9ac1d6d2…1832); part 2 unchanged.
- `compare_shards.py` (output in `compare.log`): of 911 tensors in part 1, 30 differ, all in blk.40 (the MTP
  block). No metadata change. So our Strata trunk and expert pack stay valid; only the drafter needs rebuilding.

## New drafter

Built with Strata's `tools/qwen4_mtp_rt.py --gguf <new part 1>` into
`models/qwen4/strata/mtp-rt-UD-IQ4_XS-1207/` (same layout and sizes as the old one).
Config `configs/strata-gguf-int8-mtp1207-128k.json` (also in `../qwen4-engines-2026-12-05/configs/`) differs from
`strata-gguf-int8-mtp-128k.json` only in the `qwen4_mtp` path and log name.

## Speed (RTX 4070 Ti SUPER 16 GB, `mtp_sweep.py`, same method as engines_sweep.py)

Writing: three 1,024-token answers, temperature 1.0 (model-card sampling). Reading: ~10.6K and ~29.7K-token prompts.

| Case (order run) | Writing tok/s (3 runs) | Median | Read ~10.6K | Read ~29.7K | VRAM |
|---|---|---|---|---|---|
| New | 196.5, 182.1, 206.5 | 196.5 | 3,359 | 4,176 | 15,574 MiB |
| Old | 199.5, 194.4, 193.6 | 194.4 | 3,290 | 4,039 | 15,710 MiB |
| New again | 203.0, 190.0, 204.1 | 203.0 | 3,374 | 4,169 | 15,679 MiB |
| Old again | 185.1, 182.6, 174.5 | 182.6 | 3,339 | 4,145 | 15,724 MiB |

- New drafter: mean of medians 199.8 tok/s; old: 188.5 tok/s, about +6%. Single runs overlap (new 182–207,
  old 175–200), so the gain is small and within run-to-run noise at temperature 1.0. The new drafter was never
  slower in a paired round.
- Reading speed and VRAM are the same, as expected (the drafter is not used when reading).
- The engine logs do not report MTP acceptance rates, so the cause of the difference can't be shown directly.

## First attempt, discarded

`engines-run1-contended.jsonl` / `sweep-run1.log`: the first three of four cases read at ~1,100–1,300 tok/s
(a third of normal) and took ~40 s to load instead of ~18 s, so the machine was contended (desktop apps hold
~1.2 GB VRAM; the engine needs ~15.7 GB of 16 GB). The rerun logged desktop VRAM before each case
(1,170–1,198 MiB) and all four cases read at normal speed.

## Switched (2026-12-08)

`../qwen4-engines-2026-12-05/configs/strata-gguf-int8-mtp-128k.json`, used by engines_sweep.py, run_pi.py and the
GSQ scripts, now points `qwen4_mtp` at `mtp-rt-UD-IQ4_XS-1207`. Results recorded before 8 Dec with that config
(Pi 44/50 and 43/50, the orchestrated runs A/B/C, 182 tok/s writing) used the old drafter. The copies in
`configs/` here are kept as they were tested, so `mtp_sweep.py` still compares old against new.
