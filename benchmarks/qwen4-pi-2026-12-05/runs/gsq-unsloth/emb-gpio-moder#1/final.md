Done. Deliverables in the current folder:

- **`answer.c`** — implements `pa5_output(void)` using a read-modify-write on `GPIOA->MODER`: clears bits `[11:10]` (pin 5's field) and sets them to `01` (general-purpose output), leaving every other pin's mode untouched. Starts with `#include "board.h"`.
- **`answer.md`** — brief explanation of the MODER bit layout and the masking logic.

Verified it compiles for the target with the given `arm-none-eabi-gcc` command (no warnings with `-Wall -Wextra`).