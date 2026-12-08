Compiles cleanly. Done.

**`answer.c`** sets up SysTick for a 1 ms period at 72 MHz:
- `LOAD = 72000 - 1 = 71999` — the counter counts down 72000 core-clock cycles (72 MHz × 1 ms) before it reloads and fires the interrupt.
- `VAL = 0` clears the current value so the first period is full length.
- `CTRL` enables the core clock source (`CLKSOURCE`), the SysTick interrupt (`TICKINT`), and the counter (`ENABLE`).

The interrupt frequency is `72000000 / 72000 = 1000 Hz` → 1 ms. No call to `SysTick_Config()`.