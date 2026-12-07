Done. Files in this folder:

- **`answer.c`** — `systick_init()` programs SysTick directly (no `SysTick_Config()`):
  - `LOAD = 72000 - 1 = 71999` (72 MHz → 72,000 cycles per 1 ms; counter runs LOAD→0)
  - `CTRL = CLKSOURCE | TICKINT | ENABLE` → processor clock, interrupt enabled, counter running
  - `VAL = 0` to clear the current value
- **`answer.md`** — brief explanation.

Verified it compiles for the target with the given arm-none-eabi-gcc command (`-Wall -Wextra`, no warnings).