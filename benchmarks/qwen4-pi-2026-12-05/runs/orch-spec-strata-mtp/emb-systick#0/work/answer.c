#include "board.h"

/* STM32F1 core clock: 72 MHz */
#define CPU_HZ        72000000UL
#define PERIOD_HZ     1000UL
/* Down-counter counts LOAD, LOAD-1, ..., 0 => LOAD+1 cycles per period */
#define RELOAD_VALUE  (CPU_HZ / PERIOD_HZ - 1UL)   /* 71999 */

void systick_init(void)
{
    /* 1. Disable the counter so nothing runs with a wrong configuration. */
    SysTick->CTRL &= ~SysTick_CTRL_ENABLE_Msk;

    /* 2. Clear the current value so the first period is a full one. */
    SysTick->VAL = 0UL;

    /* 3. Program the reload value (still disabled). */
    SysTick->LOAD = RELOAD_VALUE;

    /* 4. Enable counter + interrupt, clocked from the processor clock
     *    (CLKSOURCE = 1). Single write so the counter never runs
     *    misconfigured. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}