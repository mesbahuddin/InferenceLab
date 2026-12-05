Done. Summary:

- **`answer.c`** — `systick_init(void)` that:
  - Sets `SysTick->LOAD = 71999` (72 MHz ÷ 1 kHz − 1, since the counter reloads after reaching 0, giving 72,000 cycles per tick)
  - Clears `SysTick->VAL = 0` for an exact first period
  - Writes `SysTick->CTRL = CLKSOURCE_Msk | TICKINT_Msk | ENABLE_Msk` in one store: processor clock source, interrupt enabled, counter started
  - Starts with `#include "board.h"` and does not use `SysTick_Config()`
- **`answer.md`** — brief explanation of the register writes
- **Verified**: compiles cleanly with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings, `BUILD_OK`).