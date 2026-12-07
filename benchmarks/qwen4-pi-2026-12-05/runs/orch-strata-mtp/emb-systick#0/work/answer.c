#include "board.h"

/* SysTick: 1 ms interrupt from the 72 MHz processor clock (STM32F1). */
void systick_init(void)
{
    SysTick->CTRL = 0UL;                          /* disable while configuring */
    SysTick->LOAD = (72000000UL / 1000UL) - 1UL;  /* 72000 ticks per 1 ms -> reload 71999 (fits 24 bits) */
    SysTick->VAL  = 0UL;                          /* clear current value and COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk    /* processor clock (HCLK), not HCLK/8 */
                  | SysTick_CTRL_TICKINT_Msk      /* enable SysTick exception */
                  | SysTick_CTRL_ENABLE_Msk;      /* start counter */
}