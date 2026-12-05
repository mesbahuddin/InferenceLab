Done. Delivered:

- **`answer.c`** — starts with `#include "board.h"` and implements `pa5_output(void)` as a read-modify-write `GPIOA->MODER |= (1UL << (5U * 2U));`. PA5's MODER field is bits [11:10] (2 bits per pin, pin *n* at `[2n+1:2n]`); `|=` sets the field to `01` (general-purpose output) while leaving all other pins' mode bits unchanged.
- **`answer.md`** — brief explanation, including a note about critical sections if concurrent access to MODER were possible.

Verified it compiles cleanly (no warnings) for the target:

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o  → OK
```