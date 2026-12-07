#include "board.h"

/*
 * Configure SysTick to raise an interrupt every 1 ms.
 * Core (processor) clock = 72 MHz, clocked from CLKSOURCE = 1.
 * Period = 1 ms => 72 MHz * 0.001 s = 72000 ticks.
 * The reload value is (ticks - 1) because the counter counts down
 * from LOAD to 0 and wraps back to LOAD (24-bit counter, LOAD<=0xFFFFFF).
 */
void systick_init(void)
{
    SysTick->LOAD = 72000UL - 1UL;  /* reload so it fires every 1 ms */
    SysTick->VAL  = 0UL;           /* clear current value            */

    /* Processor clock source, enable interrupt, enable counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}