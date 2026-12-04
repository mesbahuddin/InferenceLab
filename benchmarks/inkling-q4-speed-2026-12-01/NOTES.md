# Inkling 2 Mini Q4: DSpark drafter and MoE expert cache (2026-12-01)

Setup: RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5. Unsloth llama.cpp `b12827-mix-034de92`,
`Inkling-2-Mini-UD-Q4_K_XL.gguf`, the launcher's exact Q4 arguments (fit target 768, `q4_0` KV, ubatch 128, batch 512,
thinking budget 64). Each case: prose (short prompt), code (short prompt), and long (13,153-token C# source + code task),
800 output tokens, seed 42, at temperature 1.0 (what the launcher uses) and 0. Script `run_q4.py`, raw rows in
`results.jsonl`, engine logs beside them.

Question raised by the YouTube study "Best Inkling 2 Mini GGUF Quant for 12GB RTX 3060" (NInfer's GPU expert cache and
DSpark drafter are what make it fast) and by the 2026-11-25 result, where DSpark on the older `b12675` was a prose/code trade.

## Decode tok/s at temperature 1.0, 64K

| Case | Prose | Code | Long code | Geo. mean | Long prefill | Peak VRAM |
|---|---:|---:|---:|---:|---:|---:|
| plain (previous launcher) | 60.8 | 61.3 | 59.3 | 60.5 | 492 | 15.6 GB |
| `--moe-cache-mib auto` | 60.6 | 61.1 | 61.5 | 61.1 | 328 | 15.7 GB |
| **DSpark, 3 drafts** | 50.6 | **92.6** | **70.0** | **68.9** | 417 | 15.5 GB |
| DSpark 3 + MoE cache | 44.3 | 65.3 | 66.9 | 57.3 | 280 | 15.9 GB |
| DSpark 5 + MoE cache | 46.2 | 80.2 | 58.3 | 60.4 | 281 | 15.8 GB |
| DSpark, 2 drafts | 54.3 | 90.5 | 61.1 | 66.9 | 406 | 15.4 GB |
| DSpark 3, `--spec-draft-p-min` 0.5 / 0.75 | 56.4 | 57.4 | 55.5 | 56.4 | 414 | 14.5 GB |

At temperature 0, DSpark 3 gave prose 58.7, code 103.0, long 84.5 (plain 64.9 / 65.0 / 62.2).
At 128K: plain 58.8 / 59.6 / 57.4 (geo. 58.6); DSpark 3 49.2 / 91.0 / 61.2 (geo. 64.9, +11%).

## Findings

- **The MoE expert cache doesn't help on a 16 GB card.** `--fit` already keeps most of the model on the GPU, decode is
  unchanged, and prompt processing drops by about a third. Combined with DSpark it is worse than DSpark alone.
- **DSpark with 3 drafts wins overall (+14% at 64K, +11% at 128K)**: code +51%, long-context code +18%, prose −17%.
  Prose acceptance is only ~19% (292/1518), code ~71% (544/763). 5 drafts is worse; 2 drafts loses less on prose but
  gains less on long code.
- `--spec-draft-p-min` turns drafting off entirely with this drafter (no draft counters), so it can't soften the prose cost.
- The `b12827` engine alone made plain Q4 faster than the `b12675` figures (60.8 vs 52.8 tok/s prose at 64K), so no
  engine update is needed for Q4. Unsloth's newer `b12858` lists no new Inkling speed work beyond what `b12827` has.

## Launcher change

`InklingQ4Tuning.DsparkDraft` (systems.json `dsparkDraft`): RTX 4070 Ti SUPER = 3, RTX 3060 = 0 until measured there. The
12 GB card already runs Q4 partly from system RAM, and the 0.5 GB drafter would push more experts off the GPU.
`test-gui-dspark.ps1` / `gui-dspark.txt`: through the launcher, a code request ran at 92.4 tok/s with 275/369 drafts
accepted on the RTX 4070 Ti SUPER preset, and 60.2 tok/s plain on the RTX 3060 preset; both unloaded cleanly.
