#include "board.h"

void systick_init(void)
{
    /* Reload value: 72 MHz / 1000 Hz - 1 = 71999 ticks per 1 ms */
    SysTick->LOAD = 72000UL - 1UL;

    /* Clear current value */
    SysTick->VAL = 0UL;

    /* Use processor clock (CLKSOURCE = 1), enable interrupt, enable counter */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk |
                    SysTick_CTRL_ENABLE_Msk;
}