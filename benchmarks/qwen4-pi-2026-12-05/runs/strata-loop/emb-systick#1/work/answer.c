#include "board.h"

void systick_init(void)
{
    /* Load value for a 1 ms period with a 72 MHz core clock:
     * 72,000,000 Hz / 1000 = 72,000 cycles; LOAD is the last count
     * (counts down from LOAD to 0 inclusive = LOAD+1 ticks). */
    SysTick->LOAD = 72000UL - 1UL;

    /* Clear current value */
    SysTick->VAL = 0UL;

    /* Use processor clock (CLKSOURCE), enable the SysTick interrupt,
     * and enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}