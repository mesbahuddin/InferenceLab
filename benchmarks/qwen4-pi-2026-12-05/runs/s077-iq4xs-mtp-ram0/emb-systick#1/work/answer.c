#include "board.h"

void systick_init(void)
{
    /* Processor clock source (CLKSOURCE = 1), not the external reference. */
    /* LOAD = 72 MHz * 1 ms - 1 = 71999 (counts 72000 edges per ms). */
    SysTick->LOAD = 71999UL;
    SysTick->VAL  = 0UL;                  /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | /* clock = core clock */
                    SysTick_CTRL_TICKINT_Msk   | /* enable SysTick IRQ */
                    SysTick_CTRL_ENABLE_Msk;     /* start the counter */
}