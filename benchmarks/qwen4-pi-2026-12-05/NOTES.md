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

## Cloud plans, local works: Opus 5.5 orchestrating Pi + Strata + MTP (2026-12-07/08)

Asked after a post claiming that a cloud model planning and a local model coding gets near-cloud quality at a quarter of
the cloud usage. Claude Code (Opus 5.5, headless, `--tools Read,Glob,Grep`) reads TASK.md and the files but cannot write
or run anything; all writing and running goes to the local model through `..\..\mcp\local-worker` (a universal stdio MCP
server; its `local_agent` tool runs the same Pi + Strata + MTP setup as `strata-mtp` in the task folder). Grading is
unchanged. Rows carry `orch` (Opus tokens, `cost_usd`) and `worker` (calls, tokens, time); logs per run in
`runs\<engine>\<task>#<n>\orchestrator.jsonl` and `worker\`. Three ways for the senior (Opus) to treat the junior (Qwen):

- **A `orch-strata-mtp`, senior dictates** (`run-orch.log`): plan, delegate, check, send back with corrections. In practice
  Opus solved every task itself and handed over the solution: the algorithm step by step in 14 of 16 coding tasks and the
  code in 2, the full bug list with fixes for embedded C, the algorithm plus exact test vectors for the repos. By line
  overlap only 0–20% of the code was copied from the task text, so Qwen still wrote the code, but not the solution.
- **B `orch-spec-strata-mtp`, spec and review only** (`run-orch-spec.log`): Opus may say what to deliver and how to
  verify it, never the approach, algorithm or code; it sends back the failing case, not the fix.
- **C `orch-hint-strata-mtp`, hints when stuck** (`run-orch-hint.log`): first call as B, with `timeout_s` 900. After a
  wrong or timed-out round Opus names the problem and gives the key idea; after a second it gives the algorithm or fix.

| | Pi alone 5 Dec | Pi alone 7 Dec | A dictates | B spec only | C hints |
|---|---|---|---|---|---|
| **Passed, as graded** | 44 | 43 | **47** | 45 | 44 |
| **Passed, grader false negatives counted** | 44 | 43 | **49** | **49** | **49** |
| Coding (16), fair | 13 | 15 | 16 | 15 | 15 |
| Embedded C (22), fair | 20 | 16 | 21 | 22 | 22 |
| Repo (12) | 11 | 12 | 12 | 12 | 12 |
| Total time | 0.69 h | 0.98 h | 0.86 h | 4.16 h | 2.32 h |
| Local output tokens | 420K | 466K | **262K** | 1,253K | 762K |
| Worker calls / task (max) | | | 1.2 (2) | 1.8 (6) | 1.5 (4) |
| Opus output tokens | | | 123K | 131K | 99K |
| Opus cache reads / writes | | | 2.02M / 458K | 3.18M / 601K | 2.32M / 467K |
| Opus `cost_usd` (usage indicator) | | | $6.53 | $8.07 | **$6.18** |

**Grader false negatives.** Every failure of all five runs was checked: coding failures regraded, embedded answers read
against the missed pattern. 11 orchestrated failures are correct answers the grader rejects; no Pi-alone failure is:
- `sys.stdout.buffer.write(...)`: `lcb_harness.run_stdin` swaps stdout for a `StringIO`, which has no `.buffer`.
  B `lcb-abc391_d`, C `lcb-abc391_d` and `lcb-abc389_f` pass 42/42 and 43/43 with a shim that adds it. (Earlier
  unsloth, strata-loop and two GSQ runs lost a task the same way; the strata-mtp runs did not.)
- `s2-dma-uart` wants the index wrap as `& (N - 1)` or `% N`. The answers wrote `& RX_BUF_MASK` (a `(SIZE - 1u)`
  macro) or `& (UART_RX_BUF_SIZE - 1u)`, which the regex misses only for the `u`: A #1, B #0 #1, C #0 #1. (Both
  Pi-alone 5 Dec failures also miss DMAR/CIRC/MINC, so they stay failures.)
- `s2-freertos-bugs#1` wants a literal 5–15 in `NVIC_SetPriority(ADC_IRQn, ...)`; A, B and C pass
  `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (= 5, unshifted, and they explain why the shifted macro is wrong).
  The 7 Dec Pi-alone failure passes the shifted `configMAX_SYSCALL_INTERRUPT_PRIORITY`, a real bug, so it stays a failure.

Real failures left: A `emb-printf#0` (`%lu` for a `uint64_t`), B `lcb-abc389_f` and C `lcb-abc392_d` (both import
numpy, which the grader's Python does not have; plain stdlib is the norm for these tasks).

Paired on the fair scores (exact sign test): against 5 Dec, A +6 −1 (p = 0.13), B +5 −0 (p = 0.06), C +5 −0 (p = 0.06);
against 7 Dec each is +7 −1 (p = 0.07). A, B and C differ from each other by one run either way. So all three
orchestrated runs are about 5–6 runs better than Pi alone, close to but not quite significant on 50 runs.

What it says:
- **Quality: yes, a senior helps, in any of the three roles.** About 49/50 against 43–44 for Pi alone. The one gain
  seen against both Pi-alone runs is `s2-dma-uart` (both samples; Pi alone misses DMAR/CIRC/MINC or the SR-then-DR
  read). The rest are tasks Pi alone fails on one day and passes on the other (lcb-3795, lcb-abc392_d, lcb-abc389_f,
  repo-cobs#1 on 5 Dec; lcb-abc394_c, emb-nvic-priority#0, emb-assert-side-effect#1, s2-hardfault-null#0 on 7 Dec):
  the senior's review makes those pass every time.
- **Who solves matters for time and local work, not for the score.** A is fastest (0.86 h, about Pi alone) and makes Qwen
  write 40% less than alone. B makes Qwen solve everything: 4.8x A's time and 4.8x its local tokens, with long trial and
  error on a few tasks (lcb-abc389_f 42 min, emb-dcache-dma#1 36 min with 6 rounds, s2-dma-uart 26–29 min with 4 rounds
  and 228K tokens each). C sits between (2.3 h, 762K).
- **Cloud usage is mostly re-reading, not writing.** Opus wrote 99–131K tokens in all three; the difference is cache
  reads, i.e. rounds: every extra worker call is another Opus turn over the whole conversation. B's review rounds made it
  the most expensive (+24% over A) even though Opus no longer works out solutions; on the coding tasks alone B was the
  cheapest ($1.38 vs $1.54), on embedded C the dearest ($4.97 vs $3.52). C was the cheapest overall ($6.18, $0.12/task):
  short specs, and it stops the extra rounds early by hinting. A Claude-alone baseline was not run, so the post's "a
  quarter of the cloud usage" is not checked here; `cost_usd` is the CLI's API-price figure, used only to compare runs.
- **When the junior solves, it reaches for "fast" idioms** (bytes I/O, numpy) that the grader cannot run: all 5
  coding failures in B and C. Opus's own code in A used plain stdout writes. Worth a line in any spec.
- Broken tool calls: 1 (`<tool_call>=` as text in C `lcb-abc397_b`, which still passed). A and B had none.

Harness bug found in the trial: `local_worker_mcp.py` started Pi through `cmd /c pi.cmd`, which cut the task at its first
newline and read `|` as a pipe (the trial's emb-hardfault took 14 worker calls, 3 of them with an empty task, and one
crashed with `'15' is not recognized`). It now starts Pi's `pi-launcher.js` with Pi's Node directly. The buggy trial is
kept in `runs\_trial-orch-cmdbug-2026-12-07\` and `trial-orch-cmdbug.jsonl`; the fixed trial (1 call, 42 s) in
`runs\_trial-orch-fixed-2026-12-07\` and `trial-orch.jsonl`.

**Decision.** For daily work, A (the senior gives the algorithm or fix, the local model writes, runs and tests) gives the
best quality per hour, with Opus usage in the same range as C. C (hints only when stuck) is the cheapest on Opus at the
same quality but takes 2.7x as long. B is the worst of both and is not worth using. Since the gain in all three comes
from Opus's review and help rather than from Qwen solving alone, a cheaper senior (Sonnet) in C or A is the next thing to try.

### Opus alone, for the "quarter of the usage" claim (2026-12-10)

The post (bebu, 6 Dec: Gemini 4 Neon in Antigravity + Qwen4-35B over a custom MCP) measured 3% vs 12% of a 5-hour
window on one Windows-XP-clone build, quality judged by eye. To check it here, engine `opus-solo`: Claude Code alone
(CLI 2.1.341, Opus 5.5) with its own Read/Write/Edit/Glob/Grep/Bash/PowerShell, no MCP, Pi's one-line prompt, no local
engine started. To keep it short, only the 11 tasks that failed in at least one earlier run, sample 0 (`run-solo.log`).
The other columns are the same 11 rows from the earlier runs.

| 11 hard tasks, sample 0 | Opus alone | A dictates | B spec only | C hints | Pi alone 5 / 7 Dec |
|---|---|---|---|---|---|
| Passed, grader false negatives counted | 9 | 10 | 10 | 10 | 7 / 7 |
| Opus `cost_usd` | $2.08 | $1.76 (85%) | $2.04 (98%) | **$1.63 (78%)** | – |
| Opus output tokens | 57.8K | 34.2K (59%) | 33.6K (58%) | **25.9K (45%)** | – |
| Local output tokens | – | 66K | 398K | 335K | 59K / 158K |
| Time | **10 min** | 14 min | 85 min | 46 min | 7 / 17 min |

- **No 4x here: offloading saved 15–22% of Opus usage, at best (C).** Handing the code to Qwen roughly halves what Opus
  writes, but most of the usage is Opus reading: the system prompt, TASK.md, the files and every round's results, re-read
  each turn. Opus alone wrote little code on these tasks anyway (1–4K tokens on most), so there is little to move.
- **The saving grows with the amount of code.** The one task where Opus alone wrote a lot (`s2-dma-uart`, 24.6K tokens,
  $0.76) cost $0.42 in A and $0.31 in C. On the small coding tasks every mode costs the same $0.07–0.08, the floor of a
  Claude Code session. The post's 4x comes from a build of thousands of lines, where writing dominates; it does not carry
  over to short, reasoning-heavy tasks like ours.
- **Quality: about the same as Opus alone.** 10/11 vs 9/11 is one run (`emb-printf`: Opus alone prints a `size_t` cast to
  `unsigned long` with `%lu`, valid C but forbidden by the answer key; it passed the same task in its trial run). Opus
  alone also imports numpy in `lcb-abc392_d`, the same failure as C, so that one is not Qwen's habit.
- **Opus alone is the fastest** (10 min against 14 for A), since Opus writes faster than Qwen's agent runs, and it uses
  no GPU.

So for our kind of work the local worker buys a modest cut in subscription use (about a fifth with C, a seventh with
A) at the same quality, for 1.4x (A) to 4.6x (C) the time. It pays off most on tasks that need a lot of code written.
