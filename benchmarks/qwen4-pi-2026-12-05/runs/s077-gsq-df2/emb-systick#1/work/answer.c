#include "board.h"

void systick_init(void)
{
    /* 72 MHz core clock, 1 ms period -> reload = 72000 - 1 = 71999.
       The counter counts down from LOAD to 0 and fires when it wraps, i.e. it
       performs LOAD + 1 ticks per period, so LOAD = 72000 - 1 gives 1 ms. */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL  = 0UL;                 /* clear the current down-counter */

    /* Select the processor clock (CLKSOURCE = 1, not the external ref clock),
       enable the interrupt, and enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}