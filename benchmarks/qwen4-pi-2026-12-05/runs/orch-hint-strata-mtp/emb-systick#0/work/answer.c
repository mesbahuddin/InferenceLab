#include "board.h"

void systick_init(void)
{
    /* 1 ms period at 72 MHz core clock: reload = (72,000,000 / 1,000) - 1 */
    SysTick->LOAD = 71999UL;

    /* Clear the current value register (any write clears it) */
    SysTick->VAL = 0UL;

    /* Select processor clock (CLKSOURCE), enable the interrupt, enable SysTick */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk |
                    SysTick_CTRL_ENABLE_Msk;
}