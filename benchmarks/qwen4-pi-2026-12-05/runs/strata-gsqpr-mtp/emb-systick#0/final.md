Done. Deliverables in the current folder:

- **`answer.c`** — `systick_init(void)`:
  - `LOAD = 72000 - 1 = 71999` (SysTick counts down and wraps, so 72 000 processor-clock ticks = 1 ms at 72 MHz; fits in the 24-bit LOAD register)
  - `VAL = 0` to guarantee a full first period
  - `CTRL = CLKSOURCE_Msk | TICKINT_Msk | ENABLE_Msk` — processor clock source, interrupt enabled, counter started (no `SysTick_Config()`)
- **`answer.md`** — short explanation of the math and register ordering.

Verified: compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (zero warnings).