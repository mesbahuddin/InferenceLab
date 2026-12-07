#include "board.h"

/* STM32F1, 72 MHz core clock: SysTick interrupt every 1 ms using the processor clock (HCLK). */
#define SYSTICK_CORE_HZ   72000000UL
#define SYSTICK_TICK_HZ   1000UL
#define SYSTICK_RELOAD    ((SYSTICK_CORE_HZ / SYSTICK_TICK_HZ) - 1UL)   /* 71999: period = LOAD + 1 = 72000 cycles */

void systick_init(void)
{
    SysTick->CTRL = 0UL;                        /* stop counter while configuring */
    SysTick->LOAD = SYSTICK_RELOAD & 0x00FFFFFFUL; /* 24-bit reload register */
    SysTick->VAL  = 0UL;                        /* any write clears current value and COUNTFLAG */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* processor clock (not HCLK/8) */
                  | SysTick_CTRL_TICKINT_Msk    /* raise SysTick exception on reaching 0 */
                  | SysTick_CTRL_ENABLE_Msk;    /* start counting */
}