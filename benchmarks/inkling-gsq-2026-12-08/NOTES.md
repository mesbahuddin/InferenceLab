# Inkling 2 Mini GSQ-RCO IQ3_S (ISTA DASLab), 2026-12-08/09

RTX 4070 Ti SUPER 16 GB, i9-14900KF, 32 GB DDR5. Question: is ISTA's GSQ-RCO IQ3_S of Inkling 2 Mini a better choice than
the launcher's Unsloth UD-Q4_K_XL?

**Decision: no. Keep UD-Q4_K_XL on Unsloth for Inkling (and Qwen4 on Strata + MTP as the Pi coding model).** GSQ fits the
card completely and is much faster (about 1.7x writing, 3-5x reading), but it passed 30/50 Pi tasks against 36/50, losing
mostly embedded C, as GSQ did on Qwen4. Its files were deleted on 2026-12-09.

## The file

- `ISTA-DASLab/Inkling-2-Mini-GSQ-RCO-GGUF` rev f0da109, `Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf`: 11,425,259,648 bytes,
  sha256 8a351537…aa4cb (matches the repo). Needs llama.cpp b12611+ (DSpark b12720+).
- The DSpark drafter used is our own `dspark-Inkling-2-Mini-Q8_0.gguf` (sha 3da00cf7…), not the repo's copy (7cca00…).

## Speed (`sweep.py`, `engines.jsonl`, `sweep.log`, `logs\`; 128K context, same method as `..\inkling-engines-2026-12-05`)

| Case | Writing tok/s | Reading short / long tok/s | VRAM |
|---|---|---|---|
| UD-Q4_K_XL, Unsloth + DSpark (launcher) | 64.9 | 371 / 377 | 15.1 GB |
| GSQ, Unsloth + DSpark | 108.4 | 1,215 / 1,193 | 13.5 GB |
| GSQ, Unsloth, no drafter | 96.6 | 1,249 / 1,198 | 12.2 GB |
| GSQ, Unsloth + DSpark, q8_0 K/V | 112.5 | 1,203 / 1,173 | 14.4 GB |
| GSQ, Strata 0.2.29 server + strata-inkling 0.1.73 | 108.7 | 1,850 / 1,751 | 12.4 GB |

On Strata all 3,072 experts sit on the GPU, so the CPU-expert problem of the 5 Dec Strata test is gone.

## Pi (`pi.py`: the `..\qwen4-pi-2026-12-05` harness and 50 tasks, `--thinking medium`, 30-minute limit per task)

| Run | Passed | Coding (16) | Embedded C (22) | Repo (12) | Time | Output tokens | 30-min timeouts |
|---|---|---|---|---|---|---|---|
| UD-Q4_K_XL, Unsloth (5 Dec) | **36** | 12 | 13 | 11 | 6.1 h | 780K | 9 |
| GSQ, Unsloth + DSpark, q8_0 K/V | 30 | 10 | 10 | 10 | 4.9 h | 719K | 7 |
| GSQ, Strata (stopped after 31 runs) | 21 of 31 | 12 | 9 of 15 | - | 3.5 h | 487K | 5 |

- Paired with UD-Q4_K_XL on the same 50 runs: only GSQ passed 3, only Q4 passed 9.
- On the 31 runs Strata finished: Strata GSQ 21, Unsloth GSQ 19, UD-Q4_K_XL 24.
- Much of the time is the model running its own test scripts until the 30-minute limit (brute-force checkers, `find /`),
  not the engine.

Run notes:
- The first Strata run failed all 50 tasks in 0 s: Pi asks for `Inkling-2-Mini-UD-Q4_K_XL` and Strata answered only to
  its own model name. Fixed with `"aliases"` in `configs\strata-gsq-128k.json`; the failed rows are kept in
  `results-strata-wrong-model-name.jsonl` and `runs\strata-gsq-wrong-model-name\`.
- The rerun was cut at 31 tasks by a Windows Update restart (02:59, 9 Dec), resumed, then stopped on request.
  Logs: `pi_run-unsloth.log`, `pi_run-strata-part1.log`, `pi_run.log`.
