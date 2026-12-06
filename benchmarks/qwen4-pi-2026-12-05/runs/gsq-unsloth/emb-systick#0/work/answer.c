#include "board.h"

void systick_init(void)
{
    /* Use the processor clock (core clock = 72 MHz), not the external reference. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk;

    /* 1 ms at 72 MHz -> 72000 clock cycles -> reload value 72000 - 1. */
    SysTick->LOAD = 72000UL - 1UL;

    /* Start counting from the reload value. */
    SysTick->VAL  = 0UL;

    /* Enable the SysTick interrupt and the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
}