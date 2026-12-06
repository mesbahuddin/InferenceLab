# Qwen4-35B-A3B GSQ-RCO IQ3_XXS (ISTA DASLab), 2026-12-06

RTX 4070 Ti SUPER 16 GB. Question: is ISTA's GSQ-RCO IQ3_XXS (3.25 bpw) a better choice than our UD-IQ4_XS for Pi?

**Decision: no. Keep Strata + MTP on UD-IQ4_XS.** GSQ answers about as well as UD-IQ4_XS on the same engine
(37 vs 36 of 50) and reads prompts 2–3x faster on llama.cpp. But Strata can't load it (no IQ1_M kernels), and
Strata + MTP on UD-IQ4_XS is still far ahead: 44/50 in 0.69 h.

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
- **Strata 0.2.26 / engine 0.1.74 can't run GSQ.** `gsq_strata_prep.py` builds the trunk and pack without trouble, but
  the engine stops at load: layer 1's experts are IQ1_M/IQ2_XXS, which it has no GPU kernels for. The rerun of the
  UD-IQ4_XS baseline in `gsq_sweep.py` failed on a config-path bug (`strata(..., here=False)` still uses the overridden
  `S.HERE`); the 5 Dec baseline stands.

## Pi accuracy (`..\qwen4-pi-2026-12-05\run_pi.py --engines gsq-unsloth`, 50 runs, thinking medium)

| Engine / model | Passed | Coding (16) | Embedded C (22) | Repo (12) | Time | Output tokens | Hit 32K cap |
|---|---|---|---|---|---|---|---|
| GSQ IQ3_XXS, Unsloth engine | **37** | 9 | 18 | 10 | 1.71 h | 405K | 5 |
| UD-IQ4_XS, Unsloth engine | 36 | 12 | 14 | 10 | 1.57 h | 380K | 3 |
| UD-IQ4_XS, Strata + MTP | **44** | 13 | 20 | 11 | 0.69 h | 420K | 3 |

Paired:
- **Against UD-IQ4_XS on the same engine:** 6 runs pass only on GSQ and 5 only on UD-IQ4_XS, so it's a tie.
  GSQ is weaker at coding (it hit the 32K output limit more often) and stronger at embedded C.
- **Against Strata + MTP:** 2 pass only on GSQ and 9 only on Strata.

There were no broken tool calls (`<tool_call>=`). Logs: `run-gsq.log`, `runs\gsq-unsloth\`.

## When to look again

If a later Strata engine adds IQ1_M/IQ2_XXS kernels, GSQ's smaller experts and faster prompt
reads could be worth retesting there.
