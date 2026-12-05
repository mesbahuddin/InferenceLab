Done.

- **`answer.c`** — `pa5_output(void)` sets PA5's `MODER` field (bits [11:10]) to `01` (general-purpose output) via a read-modify-write with mask `3 << 10`, preserving every other pin's mode. Starts with `#include "board.h"` and compiles cleanly for the target with the given `arm-none-eabi-gcc` command under `-Wall -Wextra`.
- **`answer.md`** — brief explanation of the MODER bit layout and the RMW approach, plus a note that a critical section would be added in a full CMSIS/FreeRTOS environment (the provided `board.h` doesn't declare `__disable_irq` etc.).