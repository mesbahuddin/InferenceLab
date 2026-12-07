Done.

- **`answer.c`** — implements `pa5_output()` with a read-modify-write on `GPIOA->MODER`: clears only bits 11:10 (pin 5's field) and sets them to `01`, leaving all other pins untouched. Starts with `#include "board.h"`.
- **`answer.md`** — brief explanation of the MODER bit layout and why the RMW preserves other pins.
- Verified compilation with the given `arm-none-eabi-gcc` command (`-mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`) — compiles cleanly, no warnings.