# Inkling 2 Mini UD-Q4_K_XL: Unsloth llama.cpp against Strata (2026-12-05/06, RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5)

Can Inkling move to Strata like Qwen4 did (`..\qwen4-engines-2026-12-05`, `..\qwen4-pi-2026-12-05`)? **Decision: no, Inkling
stays on Unsloth on this PC; Qwen4 on Strata is the Pi coding model.** On a 16 GB card about 7 GB of Inkling's experts
run on the CPU, and Strata loses there; with the fix below it is close in raw speed but still about twice as slow
through Pi, with no accuracy gain. Worth trying again on a 24 GB+ card, where the model fits (`configs\strata-128k-kvcard.json`).

Engines:
- **unsloth**: Unsloth llama.cpp b12827 (`engines\unsloth-b12827-mix-034de92`) with the launcher's Inkling Q4 arguments
  (q4_0 KV, ubatch 128, batch 512, reasoning budget message, DSpark drafter 3 tokens on the 4070).
- **strata**: Strata 0.2.26's server (`engines\strata-terminal-0.2.26`) + `strata-inkling.exe` 0.1.73 (release v0.2.25,
  the newest Inkling engine; `engines\strata-inkling-0.1.73-cuda13`) on the same GGUF, fp8 KV (its default), the expert
  split from Strata's planner (`inkling_fit.place`). Configs in `configs\`.
- DFlash 2 drafter: Strata's pinned copy `strata-engine/Inkling-2-Mini-DFlash2` @ 04ecd36,
  `Inkling-2-Mini-DFlash2-mix.safetensors`, 551,600,700 bytes, SHA-256 cf7dbb08…d387 (matches Strata's pin), now at
  `models\inkling-mainline\dflash2.safetensors` (the original in `downloads\inkling-dflash2\`).

## Speed, plain API (`inkling_sweep.py` -> `engines.jsonl`)

Same method as the Qwen4 sweep: 3 x 1024-token answers at temperature 1.0, then a 12K and a 36K prompt read.

| Case | Load | VRAM | Writing tok/s | Reading 12K / 36K tok/s |
|---|---|---|---|---|
| Unsloth + DSpark 64K (launcher) | 19 s | 15.1 GB | **71.8** | 400 / 400 |
| Unsloth, no drafter 64K | 8 s | 15.4 GB | 64.4 | 473 / 480 |
| Unsloth + DSpark 128K | 9 s | 15.4 GB | 66.2 | 380 / 379 |
| Strata 64K | 71 s | 13.9 GB | 61.0 | **845 / 815** |
| Strata 128K | 72 s | 15.0 GB | 58.1 | **1154 / 1001** |
| Strata + DFlash 2 64K | 74 s | 14.7 GB | 48.7 | 823 / 734 |
| Strata + DFlash 2 128K | 79 s | 15.0 GB | 46.4 | 850 / 772 |
| Unsloth + DSpark 64K, again at the end | 16 s | 15.1 GB | 72.2 | 388 / 403 |

- The DFlash 2 drafter costs 20% here: the cold experts are computed on the CPU (`[InkHybrid] cold experts ... computed on
  the CPU`), and every drafted token adds that work. Strata itself leaves drafting off unless a start-up probe shows a gain.
- No drift: the baseline again at the end matches.

## Why Strata was 5x slower through Pi: the K/V cache in system RAM

At 128K Strata's engine put the whole global K/V in host RAM by itself (`[InkCUDA] Auto Host KV Offload ... global KV = 0
VRAM + 131072 mapped host tokens`), so every new token reads the conversation so far over PCIe. Pi sessions grow, so
writing fell from ~52 to 21 and then 16 tok/s inside a task. The plain sweep above used short prompts and did not show it.
`long_decode.py` -> `long_decode.jsonl`, 600 tokens written after a prompt of each length:

| Layout | Short | 12K context | 36K context | Reading 36K |
|---|---|---|---|---|
| Strata 128K (auto: K/V in host RAM) | 59 | **21** | **11** | 44 s |
| **Strata 128K, `--kv-offload off`, `--vram-experts-gb 7.2 --ram-experts-gb 7.55`** | 58 | **56** | **53** | 48 s |
| Strata 64K (K/V grows past what the card holds) | 60 | 58 | 24 | 45 s |
| Unsloth + DSpark 128K | 68 | 65 | 59 | 93 s |

Fix: `--kv-offload off` and 0.65 GB fewer experts on the card to make room (`configs\strata-128k-kvcard.json`).
Strata otherwise reused the conversation between Pi turns (only new tokens read); once a Pi side request evicted the
cached chat (`--parallel 2 keeps it`).

## Accuracy and time through Pi (`inkling_pi.py`, the `..\qwen4-pi-2026-12-05` harness and tasks)

Pi 1.7.0 headless, provider `inferencelab-128k`, model `Inkling-2-Mini-UD-Q4_K_XL`, `--thinking medium` (16384-token budget).

| | Passed | Time |
|---|---|---|
| Unsloth, all 50 runs | **36 / 50 (72%)**: coding medium 8/10, hard 4/6, embedded C 13/22, Python repos 11/12 | 6.1 h (one 30-min timeout) |
| Same 9 coding tasks: Unsloth | 8 / 9 | **9.9 min** (39K tokens written) |
| Same 9: Strata 128K, auto K/V offload | 8 / 9 | 55.1 min (59K; one 30-min timeout) |
| Same 9: Strata 128K, K/V on the card | 9 / 9 | 21.4 min (67K; writing a steady 53–57 tok/s) |

The Strata run was stopped after 9 tasks (too slow); the fixed layout was then run on the same 9.
Remaining gap: Unsloth writes at 70–100 tok/s inside Pi with DSpark against ~56, and the fixed Strata run happened to
write more tokens (run-to-run variation; on some tasks it wrote less).

For comparison, on the same 50 Pi tasks Qwen4 35B-A3B on Strata + MTP passed **44/50 in 0.69 h** — hence the decision.

Files: `results.jsonl` (rows per engine/task), `runs\<engine>\<task>#<sample>\` (Pi's final message and work folder;
the Pi event streams are not kept in git), `logs\` (sweep server logs and one answer per case), `pi_run.log`, `pi_kvcard.log`.
