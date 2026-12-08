#include "board.h"

void systick_init(void)
{
    /* Use the processor clock (not the external reference clock).
     * CLKSOURCE = 1 selects the core clock. */
    SysTick->LOAD = (72000UL - 1UL);  /* 72 MHz / 1000 = 72000 ticks per 1 ms; LOAD is value-1 */
    SysTick->VAL  = 0UL;             /* clear current value to start counting fresh */

    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* clock source = processor clock */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable the counter */
}