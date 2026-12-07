# Qwen4-35B-A3B GSQ-RCO IQ3_XXS (ISTA DASLab), 2026-12-06

RTX 4070 Ti SUPER 16 GB. Question: is ISTA's GSQ-RCO IQ3_XXS (3.25 bpw) a better choice than our UD-IQ4_XS for Pi?

**Decision: no. Keep Strata + MTP on UD-IQ4_XS.** GSQ answers about as well as UD-IQ4_XS on the same engine
(37 vs 36 of 50) and reads prompts 2–3x faster on llama.cpp. Strata can run it two ways (below, 7 Dec), and it writes
~8% faster there than UD-IQ4_XS (~197 vs 182 tok/s with MTP). But it scores 38–39/50 against UD-IQ4_XS's 44/50 on the
same engine, losing mostly embedded-C tasks, and it writes ~25% more tokens, so the speed gain is gone.

One-slide summary: `slide\gsq-vs-iq4xs.png` (also `slide\gsq-vs-iq4xs.html`; the Slides source is in `slide\project\`).

## The file

- `downloads\gsq-rco-qwen4\Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-00001-of-00002.gguf`: 15,537,914,144 bytes,
  sha256 187f5736…457d (matches the repo, rev e16ce2d). The repo's allocation list and our header dump
  (`tensors.txt`) are next to it.
- The file declares 2 parts (912 tensors). Part 2 is only the n-gram table (`per_layer_token_embd`, IQ4_NL), the same as
  our UD-IQ4_XS part 2, so `models\qwen4\GSQ-RCO-IQ3_XXS\` holds hard links: part 1 → the download, part 2 → the
  UD-IQ4_XS part 2. That avoided a 41 GB download.
- There is no vision part (mmproj), so the GSQ runs have no vision.
- Some layers' experts use IQ1_M and IQ2_XXS (ggml types 29/16).

## Speed (`gsq_sweep.py`, results in `engines.jsonl`; 128K context)

| Case | Writing tok/s | Reads ~10K / ~30K tok/s | VRAM MiB |
|---|---|---|---|
| GSQ, Unsloth b12966 (launcher), `--moe-cache-mib auto` | 96.0 | 1048 / 1001 | 15517 |
| UD-IQ4_XS, Unsloth b12966, same day | 88.1 | 521 / 611 | 15466 |
| GSQ, llama.cpp b13004 | 88.7 | 1751 / 1758 | 15425 |
| GSQ, llama.cpp b13004 + MTP 3 | 69.7 | 1337 / 1323 | 15507 |
| GSQ, b13004, all layers on the GPU, q8_0 K/V | 61.8 | 124 / 104 | 15830 (spills into shared memory) |
| Strata + MTP, UD-IQ4_XS (5 Dec) | ~180 | 3000+ | |

- Forcing every layer onto the card overfills 16 GB, and the driver spills into shared memory. Leave `--fit on`.
- MTP slows llama.cpp down here, as it did with UD-IQ4_XS.
- **Strata 0.2.26 / engine 0.1.74 can't load the file as published.** The cause is the expert *down* projections of
  layers 1, 2, 3, 12, 28 and 35, stored as IQ2_XXS / IQ2_XS / IQ2_S: the engine's down kernel list
  (`engine/src/kernels/cuda/iq_kernels.cu`, `STRATA_D_FMTS`) has no 2-bit i-quants. Gate/up in those formats, IQ1_M
  included, is supported. (The 6 Dec note blamed IQ1_M; that was wrong. The load error prints `?` for the type name.)

## Strata (7 Dec)

Two ways to make it load:

1. **Convert the six down tensors to Q8_0** (`gsq_q8down.py`, log `q8down.log`) → `models\qwen4\GSQ-RCO-IQ3_XXS-q8down\`.
   Every other tensor is copied byte for byte. The file grows 1.22 GB (16.76 GB). Largest error per tensor
   3.0–4.1e-3 of its max |w|, i.e. the 2-bit values survive almost exactly. Runs on the released engine.
   Configs `strata-gsq8d-*`.
2. **Build engine 0.1.74 with Niko1221/Strata#7896** (the 2-line fix adding the IQ2 types to the down list) →
   `engines\strata-q4-lite-0.1.74-pr7896-sm89\` (the released folder with a locally built `strata.exe`; see its
   `LOCAL-BUILD.txt`). Build files in `build\strata-engine-0.1.74-pr7896\` (`build.bat`, `build.log`): CUDA 13.2,
   VS 2022 BuildTools, sm_89 only, `-DSTRATA_GEOMETRY=q4_lite`. Fixes needed: copy `tools\` and `terminal\` next to the
   engine source, and `-DSTRATA_BUILD_HY4_FLASH=OFF` (CUDA 13.2's CCCL needs `/Zc:preprocessor` in those files).
   Configs `strata-gsqpr-*`; the original 6 Dec trunk and pack.

Community, as of 7 Dec: #7896 is open (also in the #8211 stack); #8514 adds full GSQ support; #8499 reports GSQ
IQ3_XXS at 84.6 tok/s (120.5 with MTP) on an R9700. Issues #7895, #8356. Releases 0.2.27 / 0.2.28 don't include the fix.

Speed, 128K context, int8 K/V (`gsq_sweep.py`):

| Case | Writing tok/s | Reads ~10K / ~30K tok/s | VRAM MiB |
|---|---|---|---|
| GSQ, Q8_0 down, released engine | 155.0 | 2881 / 3475 | 15587 |
| GSQ, Q8_0 down, released engine + MTP | 196.4 | 2839 / 3429 | 15529 |
| GSQ as published, engine + #7896 | 158.0 | 2712 / 3344 | 15513 |
| GSQ as published, engine + #7896 + MTP | 198.5 | 2712 / 3299 | 15557 |
| UD-IQ4_XS, released engine + MTP (same day) | 182.3 | 3422 / 4228 | 15554 |

Both routes run at the same speed. GSQ writes ~8% faster than UD-IQ4_XS and reads prompts ~20% slower.

## Pi accuracy (`..\qwen4-pi-2026-12-05\run_pi.py --engines gsq-unsloth strata-gsq8d-mtp strata-gsqpr-mtp`, 50 runs each, thinking medium)

| Engine / model | Passed | Coding (16) | Embedded C (22) | Repo (12) | Time | Output tokens | Hit 32K cap |
|---|---|---|---|---|---|---|---|
| GSQ IQ3_XXS, Unsloth engine | 37 | 9 | 18 | 10 | 1.71 h | 405K | 5 |
| UD-IQ4_XS, Unsloth engine | 36 | 12 | 14 | 10 | 1.57 h | 380K | 3 |
| GSQ, Q8_0 down, Strata + MTP | 39 | 14 | 15 | 10 | 0.92 h | 527K | 5 |
| GSQ as published, Strata #7896 + MTP | 38 | 14 | 14 | 10 | 1.50 h* | 570K | 5 |
| UD-IQ4_XS, Strata + MTP | **44** | 13 | 20 | 11 | 0.69 h | 420K | 3 |

\* 0.5 h of it is one task (lcb-abc397_b#0) that hit the 30-minute limit: the model ran a brute-force checker that
never finished. Without it, ~1.0 h, in line with the Q8_0-down run.

Paired:
- **GSQ against UD-IQ4_XS on the Unsloth engine:** 6 pass only on GSQ and 5 only on UD-IQ4_XS, a tie.
  GSQ is weaker at coding there (it hit the 32K output limit more often) and stronger at embedded C.
- **The two Strata GSQ routes:** only 5 of 50 runs differ (2 one way, 3 the other), so it behaves as the same model; the Q8_0 conversion costs nothing.
- **GSQ (#7896) against UD-IQ4_XS on Strata:** 2 pass only on GSQ, 8 only on UD-IQ4_XS (the Q8_0-down run: 1 vs 6).
  The losses are embedded C: emb-hardfault, s2-freertos-bugs, s2-hardfault-null (both samples each), plus repo-cobs.
  On Strata GSQ codes as well as UD-IQ4_XS (14 vs 13) but loses ~6 embedded-C tasks.

There were no broken tool calls (`<tool_call>=`) in any run. Logs: `run-gsq.log`, `run-gsq8d.log`, `run-gsqpr.log`
and `runs\<engine>\` in `..\qwen4-pi-2026-12-05\`.

## When to look again

If a Strata release merges #7896 or #8514, the local build and the Q8_0 file can go. GSQ would be worth another look
only with a better-scoring quantization of it (e.g. IQ4-level experts); at 3.25 bpw it loses embedded-C accuracy.
