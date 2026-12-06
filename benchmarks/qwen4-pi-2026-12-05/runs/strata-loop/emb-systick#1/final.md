Done. Summary:

- **`answer.c`** — `systick_init()` programs SysTick directly (no `SysTick_Config()`):
  - `LOAD = 72000 - 1` → 72,000 core-clock ticks = 1 ms at 72 MHz
  - `VAL = 0` → clear current value for a full first period
  - `CTRL = CLKSOURCE | TICKINT | ENABLE` → processor clock, interrupt enabled, counter started last
- **`answer.md`** — explanation of the calculation and register fields.

Verified it compiles for the target with the provided `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings/errors).