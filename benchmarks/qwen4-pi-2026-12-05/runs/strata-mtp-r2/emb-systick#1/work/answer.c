#include "board.h"

void systick_init(void)
{
    /* Reload value: 72 MHz / 1000 Hz - 1 = 71999.
     * The -1 is because the counter counts down LOAD..0 (LOAD+1 ticks). */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL  = 0UL;                    /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* processor clock (not external ref) */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable the counter */
}