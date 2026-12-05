# Qwen4 35B-A3B through Pi: launcher engine vs Strata 0.2.26 + MTP (2026-12-05, RTX 4070 Ti SUPER 16 GB)

Does Strata's much faster engine (191 against 85 tok/s, `..\qwen4-engines-2026-12-05`) give answers as good as the
launcher's? Pi 1.7.0 ran headless (`pi --print --no-session`, its own system prompt and read/bash/edit/write tools,
`--thinking medium` = Qwen effort "high", provider `inferencelab-128k`, no MCP/extensions/skills/context files) in a fresh
folder per task, and each result was graded from the files Pi left:

- 16 LiveCodeBench problems (10 medium, 6 hard, a seeded pick from the 2026-12-04 study's 60): `TASK.md` plus sample
  tests in `samples/`; Pi writes `solution.py`; graded by the study's `lcb_harness.py` on all public and private tests.
- The study's 11 embedded-C tasks x 2: stand-in headers in `include/board.h` and the arm-none-eabi-gcc command to check
  compilation; Pi writes `answer.c` and/or `answer.md`; graded by the study's `grade_embedded` (compile + answer key).
- 6 small Python repositories x 2 (`repo_tasks.py`: COBS framing, CRC-16 variants, ring buffer, intervals, INI parser,
  a three-module telemetry package), each a bug to fix plus a feature to add; graded by hidden unittest tests.
  `python -I repo_tasks.py` proves every repo fails as given and passes with a reference fix.

Engines, each on port 8080 at 128K: **unsloth** = Unsloth llama.cpp b12966 with the launcher's exact Qwen4 arguments
(f16 KV, MoE cache auto, warm-up); **strata-mtp** = Strata's server + engine 0.1.74 on our UD-IQ4_XS, int8 KV, the MTP
drafter (`configs\strata-gguf-int8-mtp-128k.json` from the engines folder). `run_pi.py` runs it, `analyze.py` summarises
`results.jsonl`; every run's Pi event stream, final message and work folder are under `runs\<engine>\<task>#<sample>\`.

| Group | Launcher engine (Unsloth b12966) | Strata 0.2.26 + MTP |
|---|---|---|
| **All 50 runs** | **72.0% (36)** | **88.0% (44)** |
| Coding, medium (10) | 70% (7) | 80% (8) |
| Coding, hard (6) | 83% (5) | 83% (5) |
| Embedded C (22) | 64% (14) | 91% (20) |
| Python repos, hidden tests (12) | 83% (10) | 92% (11) |
| Median time per run | 37 s | 15 s |
| Total time for the 50 runs | 1.57 h | 0.69 h |
| Median output tokens per run | 2,418 | 2,726 |
| Timeouts / Pi errors / no answer file | 0 / 0 / 1 | 0 / 0 / 0 |

Paired on the same 50 runs: only the launcher engine passed 2, only Strata passed 10, McNemar exact p = 0.039. The
launcher engine's failures that Strata passed were read by hand: real mistakes (an assert with a side effect
recommended as the fix, a MODER write that never clears the field, clean+invalidate after RX DMA, COBS wrong on the
standard vectors, wrong coding answers that passed the samples, a hard problem where the 32K output limit ran out
while thinking) except one borderline answer-key miss ("stacked SP" where the key wants MSP or "stack pointer");
counting that as a pass gives 37 against 44, p = 0.07.

- **Strata + MTP gives answers at least as good as the launcher's engine** through Pi, and finishes the same work in
  44% of the time. The extra passes may partly be chance (one sample per coding task, 50 runs), but there is no sign
  that its converted tensors, int8 KV or MTP drafting hurt quality.
- The launcher engine's embedded score here (64%) matches the 2026-12-04 study's 68% for the same settings over the
  plain API, so the harness agrees with the earlier one.
- Pi's tool calls worked on Strata's server without errors (it accepts Pi's model id and reasoning_effort).
- The smoke test found a grader bug (SysTick reloads written `72000UL - 1UL`); it was fixed in the study's
  `embedded_tasks.py` and the study regraded (7 rows, conclusion unchanged).

Not tested: long filled contexts on Strata through Pi, vision, and a second sample of the coding tasks.
