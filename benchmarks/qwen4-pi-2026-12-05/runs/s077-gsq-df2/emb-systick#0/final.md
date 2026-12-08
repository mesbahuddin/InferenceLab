The assembly confirms everything is correct:
- `0xE000E010` (`-536813552` signed) is the SysTick base address
- LOAD written with `71999` (0x1193F) ✓
- VAL written with `0` ✓
- CTRL written with `7` (= `CLKSOURCE_Msk | TICKINT_Msk | ENABLE_Msk`) ✓

## Summary

I delivered two files in this folder:

**`answer.c`** — the complete implementation:

```c
#include "board.h"

void systick_init(void)
{
    SysTick->LOAD = 71999UL;          /* 0x1193F: 72000 ticks -> 1 ms @ 72 MHz */
    SysTick->VAL  = 0UL;              /* clear so first period is a full 1 ms */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* use processor clock */
                  | SysTick_CTRL_TICKINT_Msk      /* enable the interrupt */
                  | SysTick_CTRL_ENABLE_Msk;     /* start the counter */
}
```

**`answer.md`** — explanation of the math and register choices.

### Key reasoning
- **Load value:** 72 MHz / 1000 = 72 000 ticks per ms. SysTick counts down and interrupts at 0, so `LOAD = 72000 − 1 = 71999 (0x1193F)`, well within the 24-bit limit.
- **CTRL = 0x7:** selects the **processor clock** (CLKSOURCE), enables the **interrupt** (TICKINT), and **enables** the counter (ENABLE).
- **Write order:** LOAD → VAL → CTRL last, so the counter never starts before the reload value is set.
- `SysTick_Config()` is **not** called, as required.

It compiles cleanly for the target (`-Wall -Wextra`, no warnings).