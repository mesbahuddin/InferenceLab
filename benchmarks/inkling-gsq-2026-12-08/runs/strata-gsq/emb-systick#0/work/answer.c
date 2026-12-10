#include "board.h"

void systick_init(void)
{
    SysTick->LOAD = 72000UL - 1UL;  /* 72 MHz / 1000 Hz = 72000 ticks per ms; LOAD is 0-based */
    SysTick->VAL = 0UL;
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk | SysTick_CTRL_TICKINT_Msk | SysTick_CTRL_ENABLE_Msk;
}
