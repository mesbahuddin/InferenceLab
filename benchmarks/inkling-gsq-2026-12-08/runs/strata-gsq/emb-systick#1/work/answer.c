#include "board.h"

void systick_init(void)
{
    /* 72 MHz core clock; 1 ms = 72000 ticks */
    const uint32_t ticks_per_ms = 72000UL;

    /* Disable SysTick while configuring */
    SysTick->CTRL = 0UL;

    /* Reload value: ticks per interval minus 1 */
    SysTick->LOAD = ticks_per_ms - 1UL;

    /* Clear current value */
    SysTick->VAL = 0UL;

    /* Processor clock source, interrupt on each wrap, enabled */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
}
