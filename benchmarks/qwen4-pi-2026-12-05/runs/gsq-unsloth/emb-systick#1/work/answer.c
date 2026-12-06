#include "board.h"

/*
 * Configure the ARM Cortex-M SysTick timer to fire an interrupt every 1 ms.
 *
 * STM32F1 core clock = 72 MHz.
 * Number of processor cycles in 1 ms = 72 000 000 / 1 000 = 72 000.
 *
 * The SysTick counter counts DOWN from LOAD to 0 (inclusive), then reloads.
 * The number of ticks per period is therefore LOAD + 1, so:
 *
 *     LOAD = 72000 - 1 = 71999
 *
 * CTRL bits used:
 *   bit 2 (CLKSOURCE) = 1  -> select the processor clock (not the external ref)
 *   bit 1 (TICKINT)   = 1  -> enable the SysTick exception/interrupt
 *   bit 0 (ENABLE)    = 1  -> start the timer
 *
 * SysTick_Config() is deliberately NOT used, per the task requirements.
 */
void systick_init(void)
{
    /* Clear the current value so the counter starts from a known state. */
    SysTick->VAL = 0UL;

    /* Reload value: 72000 ticks -> period of 1 ms at 72 MHz. */
    SysTick->LOAD = 72000UL - 1UL;

    /* Use processor clock, enable the interrupt, and enable the timer. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}