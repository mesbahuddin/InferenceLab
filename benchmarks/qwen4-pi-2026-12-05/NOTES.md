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

## Strata's Loop add-on through Pi (2026-12-06)

Engine `strata-loop`: the strata-mtp setup without MTP, with Strata's own Loop add-on
(`downloads\strata-qwen4-hf\Qwen4-35B-A3B-Loop.safetensors`, 147 MB, `--loop-passes 2 --loop-coda universal`; layers
12-27 run twice for every token; config `..\qwen4-engines-2026-12-05\configs\strata-gguf-int8-loop-128k.json`). Strata runs
the Loop only when thinking is on, which Pi's `--thinking medium` requests. Asked after a post about a different looping
adapter (Looped-Qwen4-35B-A3B, +18 points on LiveCodeBench, vLLM/Mac only). Log: `run-loop.log`.

| | Strata + MTP | Strata + Loop |
|---|---|---|
| **Passed (50 runs)** | **44 (88%)** | 40 (80%) |
| Coding, medium (10) / hard (6) | 8 / 5 | 9 / 5 |
| Embedded C (22) | 20 | 16 |
| Python repos (12) | 11 | 10 |
| Total time | **0.69 h** | 1.30 h |
| Output tokens | 420K | 367K |

- Paired on the same runs: only the Loop passed 1 (`lcb-abc392_d`), only MTP passed 5 (`emb-gpio-moder`,
  `s2-freertos-bugs` x2, `s2-hardfault-null#1`, `repo-cobs#0`); exact sign test p = 0.22. No sign of a gain.
- 2 of the Loop's 10 failures are a broken first tool call (`<tool_call>=read>` with the `<function` tag missing, so Pi
  received plain text and stopped after 2 s: `s2-dma-uart#0`, `repo-cobs#1`). No MTP or Unsloth run did this. Counting
  them out the Loop still scores 40/48, not better than MTP.
- It takes 1.9x as long (writing about 40% slower, as Strata's own Loop notice says, and no MTP drafting).

**Decision: leave the Loop off.** Strata + MTP stays the Pi coding setup.

## Strata + MTP again, fresh (2026-12-07)

The 5 Dec `strata-mtp` setup rerun unchanged as `strata-mtp-r2`: the same config, engine 0.1.74, trunk, pack, MTP files and
expert profile (none changed since 5 Dec), an idle GPU, new run folders. Log `run-mtp-r2.log`.

Pi's Git Bash uses `%TEMP%` as `/tmp`, shared by every task, and the earlier runs had left 18 task files there (checkers,
stubs, test inputs). They were moved to `runs\_tmp-leftovers-2026-12-07\` before this run, and `run_pi.py` now moves each
task's own `/tmp` files into its run folder (`runs\<engine>\<task>\tmp\`) when it ends. All earlier runs shared `/tmp`.

| Run | Passed | Coding (16) | Embedded C (22) | Repo (12) | Time | Output tokens | Hit 32K cap |
|---|---|---|---|---|---|---|---|
| 5 Dec | 44 | 13 | 20 | 11 | 0.69 h | 420K | 3 |
| 7 Dec, fresh | 43 | 15 | 16 | 12 | 0.98 h | 465K | 3 |

- 39 runs pass both times; 4 pass only now (lcb-abc392_d, lcb-3795, lcb-abc389_f, repo-cobs#1) and 5 only on 5 Dec
  (lcb-abc394_c, emb-nvic-priority#0, emb-assert-side-effect#1, s2-freertos-bugs#1, s2-hardfault-null#0). So a single
  50-run pass rate moves by a few runs on its own; 43–44 is the setup's level.
- The extra time is mostly one coding task (lcb-arc194_c: 20 min and 106K tokens, against 69K on 5 Dec).
- One broken tool call (`<tool_call>=` as text, emb-assert-side-effect#1, which failed). The 5 Dec run had none; the Loop run had 2.
- Against GSQ on Strata + MTP, the fresh run still wins clearly: 7 runs only here vs 3 only on GSQ (Q8_0 down), 8 vs 3
  (#7896 engine). The GSQ decision stands.
