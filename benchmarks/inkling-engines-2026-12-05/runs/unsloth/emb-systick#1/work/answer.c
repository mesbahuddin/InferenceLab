#include "board.h"

void systick_init(void)
{
    /* 72 MHz processor clock, target period 1 ms -> 72000 clocks */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL = 0UL;
    SysTick->CTRL = (SysTick_CTRL_CLKSOURCE_Msk |
                     SysTick_CTRL_TICKINT_Msk |
                     SysTick_CTRL_ENABLE_Msk);
}
