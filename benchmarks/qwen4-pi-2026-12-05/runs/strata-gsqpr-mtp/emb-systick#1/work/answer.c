#include "board.h"

void systick_init(void)
{
    /* Reload value for a 1 ms tick: 72 MHz core clock -> 72000 cycles. */
    SysTick->LOAD = 72000UL - 1UL;   /* counts 72000..0 inclusive */
    SysTick->VAL  = 0UL;             /* clear current down-counter */

    /* Select processor clock (CLKSOURCE = 1), enable the interrupt,
       and enable the timer. Written in one store to avoid a window
       where the interrupt could fire on a stale reload value. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}