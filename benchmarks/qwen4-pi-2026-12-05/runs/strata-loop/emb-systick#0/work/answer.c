#include "board.h"

void systick_init(void)
{
    /* SysTick counts down from LOAD+1 cycles; LOAD = 72000 - 1 gives a
       1 ms period at 72 MHz (72000 ticks per ms). */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL  = 0UL;                 /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* core clock (72 MHz), not external ref */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable the counter */
}