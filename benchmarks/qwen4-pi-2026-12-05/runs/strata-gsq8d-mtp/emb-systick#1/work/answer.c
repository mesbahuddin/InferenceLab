#include "board.h"

void systick_init(void)
{
    /* Use the processor clock (not the external reference clock). */
    SysTick->LOAD = 72000UL - 1UL;  /* 72 MHz / 1000 Hz - 1: counts 72000 edges, interrupting on the wrap */
    SysTick->VAL  = 0UL;            /* clear current value so first period is a full 1 ms */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* clock source = processor clock (72 MHz) */
                  | SysTick_CTRL_TICKINT_Msk     /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;     /* enable the counter */
}