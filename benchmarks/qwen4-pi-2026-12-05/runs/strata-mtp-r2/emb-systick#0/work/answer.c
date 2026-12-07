#include "board.h"

void systick_init(void)
{
    /* Reload value for a 1 ms tick at 72 MHz with the processor clock:
     * 72,000,000 Hz / 1000 = 72,000 cycles.
     * SysTick counts down from LOAD to 0, so LOAD = 72000 - 1 = 71999. */
    SysTick->LOAD = 72000UL - 1UL;
    SysTick->VAL  = 0UL;          /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* processor clock (Fclk = 72 MHz) */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable counter */
}