#include "board.h"

void systick_init(void)
{
    /* 72 MHz core clock, 1 ms period -> 72000 ticks.
     * SysTick is a down-counter that fires an interrupt when it reaches 0,
     * so the reload value is (ticks - 1) = 71999 = 0x1193F. */
    SysTick->LOAD = 71999UL;          /* 0x1193F */

    /* Clear the current-value register so the first period is a full 1 ms. */
    SysTick->VAL  = 0UL;

    /* Select the processor (core) clock source (CLKSOURCE=1),
     * enable the SysTick interrupt (TICKINT=1), and enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk
                  | SysTick_CTRL_TICKINT_Msk
                  | SysTick_CTRL_ENABLE_Msk;
}