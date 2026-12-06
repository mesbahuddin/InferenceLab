Done. Summary of what was delivered in this folder:

- **`answer.c`** — `void systick_init(void)` that:
  - Clears `SysTick->VAL` to start from a known state.
  - Sets `SysTick->LOAD = 72000 - 1 = 71999` (SysTick counts down from LOAD to 0 inclusive, so one period is `LOAD + 1` = 72 000 cycles = 1 ms at 72 MHz).
  - Sets `SysTick->CTRL` with all three bits: `CLKSOURCE` (processor clock), `TICKINT` (enable interrupt), and `ENABLE` (start the timer) — written last so the reload value is in place before the counter runs.
  - Does **not** call `SysTick_Config()`, as required.
  - Starts with `#include "board.h"`.

- **`answer.md`** — short explanation of the reload math, clock source, and write ordering.

- **Verified compilation** with the target toolchain (`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude`) — compiles cleanly with zero warnings.