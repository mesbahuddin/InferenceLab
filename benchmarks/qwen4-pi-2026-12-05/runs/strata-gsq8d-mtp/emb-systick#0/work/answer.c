#include "board.h"

/*
 * Configure SysTick to generate an interrupt every 1 ms.
 *
 * Core clock = 72 MHz, processor clock selected (CLKSOURCE = 1).
 * Reload value = ticks per millisecond - 1 = 72000 - 1 = 71999.
 * SysTick counts down 71999 -> 0 (that is 72000 ticks), then reloads
 * and asserts the COUNTFLAG / interrupt.
 */
void systick_init(void)
{
    SysTick->LOAD = 72000UL - 1UL; /* 72 MHz / 1000 Hz - 1 */
    SysTick->VAL  = 0UL;           /* clear current down-counter */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | /* clock source = processor clock (core clock) */
                    SysTick_CTRL_TICKINT_Msk   | /* enable SysTick interrupt */
                    SysTick_CTRL_ENABLE_Msk;     /* enable the counter */
}