Done. 

**`answer.c`** — the implementation:

```c
#include "board.h"

void pa5_output(void)
{
    /* MODER uses 2 bits per pin: PA5 -> bits 11:10. */
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2U * 5));   /* clear bits 11:10 */
    moder |=  (1UL << (2U * 5));   /* set PA5 field to 01 */
    GPIOA->MODER = moder;
}
```

Key points:
- MODER holds 2 mode bits per pin, so PA5 occupies bits 11:10.
- A read-modify-write (clear the field, then write `01` for general-purpose output) changes only PA5 and preserves all other pins' mode fields.
- `volatile` register accesses ensure the compiler doesn't optimize away or reorder the read/write.

Verified it compiles for the target with the given `arm-none-eabi-gcc` command — no warnings. Explanation added in `answer.md`.