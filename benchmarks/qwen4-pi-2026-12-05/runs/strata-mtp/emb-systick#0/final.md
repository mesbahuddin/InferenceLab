Done. Delivered files in the working folder:

- **`answer.c`** — `systick_init(void)` that:
  - Sets `SysTick->LOAD = 72000 - 1` (72 MHz / 1 ms = 72000 ticks; counter runs 71999→0 inclusive)
  - Clears `SysTick->VAL`
  - Writes `CTRL` with `CLKSOURCE` (processor clock), `TICKINT` (interrupt enable), and `ENABLE` (start counter) — no `SysTick_Config()` used
- **`answer.md`** — brief explanation of the reload math and register setup

Verified it compiles cleanly for the target with the given command (`-mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`): **BUILD_OK**, no warnings.