Task complete.

## Summary

I wrote `pa5_output(void)` to `answer.c` that configures PA5 as a general-purpose output on the STM32F4 without disturbing other pins:

```c
#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2u * 5));   /* clear bits [11:10] */
    moder |=  (1UL << (2u * 5));   /* set bits [11:10] = 01 (output) */
    GPIOA->MODER = moder;
}
```

**Key reasoning:**
- `MODER` uses 2 bits per pin; pin *n* is at bits `[2n+1:2n]`, so **PA5 → bits [11:10]**.
- Output mode `01` means bit 11=0, bit 10=1.
- A **read-modify-write** with mask `0x0C00` touches only PA5's two bits — a constant write would clobber every other pin.

**Verification:**
- Compiles cleanly with the target toolchain (`-Wall -Wextra`, no warnings).
- Disassembly confirms the intent: `bic.w #0xC00` (clear bits [11:10]) then `orr.w #0x400` (set bit 10) → MODER[11:10] = `01`.

Files delivered in the working folder:
- `answer.c` — the C implementation
- `answer.md` — explanation of the register layout and approach