# Qwen4 35B-A3B accuracy test (2026-12-04/05, RTX 4070 Ti SUPER 16 GB)

Which Qwen4 settings give the best answers for engineering work? 118 tasks per configuration, the same tasks and
seeds for every configuration:

- 60 LiveCodeBench problems (10 easy, 30 medium, 20 hard; `lcb-selection.json`), graded by running the tests;
- 22 embedded-C tasks (`embedded_tasks.py`, `s2_tasks.py`, `embedded-from-s2.md`): compiled with arm-none-eabi-gcc
  against stand-in CMSIS/HAL/FreeRTOS headers and checked against an answer key;
- 36 FreeCAD/KiCad tool-calling episodes (`agentic_tasks.py`, 12 tasks x 3) against mock MCP servers.

`run_accuracy.py` runs it, `analyze.py` summarises it (`summary.txt`), `regrade.py` regrades saved answers after a
grader fix (agentic episodes are replayed from their transcripts). Answers are in `answers/`, server logs in `logs/`.

| Configuration | All | LCB easy / medium / hard | Embedded | Agentic | Avg tokens | Minutes | vs current (McNemar) |
|---|---|---|---|---|---|---|---|
| **IQ4_XS, Default thinking (launcher)** | **81.4%** | 100 / 93.3 / 40 | 68.2% | 97.2% | 9,947 | 161 | - |
| IQ4_XS, High | 78.0% | 100 / 80 / 35 | 72.7% | 97.2% | 11,026 | 176 | -4, p 0.45 |
| IQ4_XS, Low | 78.0% | 90 / 76.7 / 45 | 72.7% | 97.2% | 8,211 | 130 | -4, p 0.52 |
| Q4_K_XL, Default | 78.8% | 100 / 76.7 / 50 | 68.2% | 97.2% | 10,318 | 211 | -3, p 0.63 |
| IQ4_XS, Off | 63.6% | 100 / 36.7 / 5 | 81.8% | 97.2% | 1,402 | 24 | -21, p < 0.001 |
| IQ4_XS, Off + presence penalty | 62.7% | 100 / 40 / 10 | 77.3% | 91.7% | 1,715 | 27 | -22, p < 0.001 |
| IQ4_XS, Default, reasoning preserve (agentic only) | - | - | - | 94.4% | - | - | -1 |
| IQ4_XS, Default, 24K thinking cap | 77.1% | 100 / 80 / 35 | 68.2% | 97.2% | 7,103 | 111 | -5, p 0.33 |

Conclusion: keep the launcher's settings (IQ4_XS, Default thinking, no cap, no preserve). Off is fine for quick tool
calls but much worse at coding.

Grader fixes made during the run (all rows regraded): compile each code block separately with standard includes, check
must_not only in the main block, accept macro-built SysTick reloads and multi-line CTRL writes, structural GPIO MODER
checks, and accept an explained inboard placement for the USB-C edge task (3 mm from the edge is impossible for a
9.5 mm footprint under the mock's edge-clearance rule). On 2026-12-05 the SysTick key also learnt reloads written
with suffixes (`72000UL - 1UL`), found by the Pi test; 7 rows changed (Low, Off, Off + pp, 24K cap), the conclusion did not.
