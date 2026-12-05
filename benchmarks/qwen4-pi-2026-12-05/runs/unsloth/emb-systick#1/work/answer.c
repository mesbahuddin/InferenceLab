#include "board.h"

void systick_init(void)
{
    /* Reload value for a 1 ms tick at 72 MHz:
     * (72,000,000 / 1000) - 1 = 71,999
     * The LOAD register is the number of counts minus one because SysTick
     * counts down from LOAD to 0 inclusive, i.e. LOAD+1 cycles per period. */
    SysTick->LOAD = 72000UL - 1UL;

    /* Clear the current value register (any write clears it). */
    SysTick->VAL = 0UL;

    /* CTRL: processor clock source (CLKSOURCE set), enable the interrupt,
     * and enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk |
                    SysTick_CTRL_ENABLE_Msk;
}