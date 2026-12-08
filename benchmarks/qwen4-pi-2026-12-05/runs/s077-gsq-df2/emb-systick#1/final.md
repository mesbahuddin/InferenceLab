Done. Files in this folder:

**`answer.c`** — the implementation:

```c
#include "board.h"

void systick_init(void)
{
    /* 72 MHz core clock, 1 ms period -> reload = 72000 - 1 = 71999. */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL  = 0UL;

    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Key points:
- SysTick counts down from `LOAD` to 0 and interrupts on wrap, so the period is `LOAD + 1` ticks. At 72 MHz, 1 ms = 72,000 ticks → `LOAD = 71999` (well within the 24-bit range).
- `VAL = 0` clears the counter so the first period is a full millisecond.
- `CTRL` is set in one volatile store selecting the processor clock (`CLKSOURCE`), enabling the interrupt (`TICKINT`), and enabling the counter (`ENABLE`) — no call to `SysTick_Config()`.

**`answer.md`** — written explanation of the approach.

Verified: compiles cleanly with the target command (`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`) with no warnings.