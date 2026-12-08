Done. Summary:

- **`answer.c`** — implements `systick_init()`:
  - `LOAD = 71999` (72000 ticks = 1 ms at 72 MHz)
  - Clears `VAL`, then sets `CTRL` with `CLKSOURCE` (processor clock) | `TICKINT` | `ENABLE`
  - No `SysTick_Config()` call
- **`answer.md`** — brief explanation of the reload math and register ordering.

Verified it compiles cleanly with the given arm-none-eabi-gcc command (`-Wall -Wextra`, no warnings).