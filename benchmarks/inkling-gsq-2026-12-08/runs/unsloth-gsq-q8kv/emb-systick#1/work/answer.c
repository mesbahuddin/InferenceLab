#include "board.h"

/* SysTick fires every 1 ms using the processor clock (72 MHz). */
void systick_init(void)
{
    const uint32_t cycles_per_ms = 72000UL; /* 72 MHz * 1 ms */

    SysTick->CTRL = 0;                       /* stop SysTick while reconfiguring */
    SysTick->LOAD = (cycles_per_ms - 1UL);   /* LOAD counts down from N to 0 */
    SysTick->VAL  = 0;                       /* reset current count */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* use processor clock */
                  | SysTick_CTRL_TICKINT_Msk    /* generate interrupt on reload */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable SysTick */
}
