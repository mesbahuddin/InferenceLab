#include "board.h"

void systick_init(void)
{
    /* Load value: 72 MHz core clock -> 72000 ticks per 1 ms.
     * Reload register is 24-bit (max 0x00FFFFFF); 71999 fits. */
    SysTick->LOAD = 72000UL - 1UL;   /* counts 71999..0 -> 72000 ticks */
    SysTick->VAL  = 0UL;             /* clear current value for a clean first period */

    /* Select processor clock (CLKSOURCE = 1), enable the interrupt, enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk
                  | SysTick_CTRL_TICKINT_Msk
                  | SysTick_CTRL_ENABLE_Msk;
}