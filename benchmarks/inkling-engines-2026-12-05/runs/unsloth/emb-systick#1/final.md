Done. `answer.c` compiles cleanly with the given command.

**What it does** (`answer.c`):
- `LOAD = 72000 - 1` — the SysTick counter auto-reloads with `LOAD` and counts down to 0, so the period is `LOAD + 1` = 72,000 cycles = 1 ms at 72 MHz.
- `VAL = 0` — resets the counter before enabling.
- `CTRL` — CLKSOURCE=1 (processor clock), TICKINT=1 (interrupt each reload), ENABLE=1 (start).

Explanation also in `answer.md`.