Compiles cleanly with `-Wall -Wextra`. Done.

**answer.c** — key points:
- `SysTick->LOAD = 72000 - 1` → 72,000 processor-clock ticks per interrupt = 1 ms at 72 MHz. (LOAD is decrement-and-compare-from-zero, hence N−1.)
- `SysTick->VAL = 0` clears the current value so the first period is a full 1 ms.
- `SysTick->CTRL` set with `CLKSOURCE_Msk` (use processor clock, not the external reference), `TICKINT_Msk` (enable the SysTick exception), and `ENABLE_Msk` (start the counter) — one write enables everything without calling `SysTick_Config()`.