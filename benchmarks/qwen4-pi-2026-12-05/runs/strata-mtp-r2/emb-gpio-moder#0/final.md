Done. Deliverables in this folder:

- **`answer.c`** — starts with `#include "board.h"`, implements `pa5_output(void)` as a read-modify-write of `GPIOA->MODER` that clears only bits [11:10] (PA5's field) and sets them to `01`, preserving all other pins' modes. Compiles cleanly with the given `arm-none-eabi-gcc` command under `-Wall -Wextra`.
- **`answer.md`** — brief explanation, including the operator-precedence pitfall (`~3UL << 10` vs `~(3UL << 10)`) I caught by inspecting the generated assembly, and the verified O2 disassembly showing only PA5's bits are modified.