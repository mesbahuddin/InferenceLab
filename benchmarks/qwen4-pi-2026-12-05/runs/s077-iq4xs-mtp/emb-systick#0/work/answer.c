#include "board.h"

void systick_init(void)
{
    /* Processor clock = 72 MHz, so 72000 ticks = 1 ms. */
    SysTick->LOAD = 72000UL - 1UL;   /* reload value: counts 72000..0 = 72000 ticks */
    SysTick->VAL  = 0UL;             /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* clock source = processor clock (HCLK) */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable the counter */
}