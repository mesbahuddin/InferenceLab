Done. Files in the task folder:

- **`answer.c`** — implements `systick_init()`:
  - `LOAD = 72000 - 1` (72 MHz ÷ 1 kHz − 1; SysTick counts down and interrupts on wrap, so 72000 ticks = 1 ms)
  - `VAL = 0` to ensure the first period is a full millisecond
  - `CTRL = CLKSOURCE | TICKINT | ENABLE` (processor clock, interrupt enabled, counter started)
  - No use of `SysTick_Config()`
- **`answer.md`** — brief explanation

Verified: compiles cleanly (no warnings) with the given `arm-none-eabi-gcc` command.