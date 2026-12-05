#include "board.h"

void systick_init(void)
{
    /* Processor clock = 72 MHz, CLKSOURCE = processor clock (bit 2 = 1).
     * 1 ms tick => 72,000,000 / 1,000 = 72,000 cycles per interrupt.
     * LOAD is a 24-bit down-counter reload value; the counter counts
     * LOAD+1 edges, so LOAD = 72000 - 1 = 71999 (fits in 24 bits). */
    SysTick->LOAD = 71999UL;

    /* Start from a known value. */
    SysTick->VAL = 0UL;

    /* Select processor clock (CLKSOURCE), enable the SysTick interrupt
     * (TICKINT) and enable the counter (ENABLE) in one write. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}