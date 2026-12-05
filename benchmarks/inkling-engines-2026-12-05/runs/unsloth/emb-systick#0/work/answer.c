#include "board.h"

void systick_init(void)
{
    /* 72 MHz core clock, target 1 ms interrupt period.
       SysTick counts down from LOAD, so LOAD = ticks_per_ms - 1. */
    SysTick->LOAD = 72000UL - 1UL;   /* 72000 - 1 = 71999 (fits 24-bit LOAD) */
    SysTick->VAL  = 0UL;             /* clear current value */

    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
}
