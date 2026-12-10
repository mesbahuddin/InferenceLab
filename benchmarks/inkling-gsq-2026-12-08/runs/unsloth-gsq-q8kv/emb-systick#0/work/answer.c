#include "board.h"

void systick_init(void)
{
    /* SysTick counts down from LOAD; interrupt fires when it reaches 0.
       72 MHz / 1000 = 72000 ticks per 1 ms -> LOAD = 71999 (24-bit field). */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL = 0UL;
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
}
