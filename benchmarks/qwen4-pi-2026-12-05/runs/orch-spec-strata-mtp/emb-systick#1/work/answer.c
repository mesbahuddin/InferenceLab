#include "board.h"

/* Core clock frequency in Hz (STM32F1, PLL configured for 72 MHz). */
#define CPU_CLOCK_HZ 72000000UL
/* Desired interrupt period in Hz (1 ms tick). */
#define TICK_RATE_HZ 1000UL

void systick_init(void)
{
    /* 1) Make sure the counter is stopped before reconfiguring it, so it
       never runs with a stale LOAD/CTRL configuration. */
    SysTick->CTRL = 0;

    /* 2) Clear the current value: writing any value clears the down-counter.
       This guarantees the first interrupt arrives after a full period. */
    SysTick->VAL = 0;

    /* 3) Reload value: counter counts RELOAD+1 cycles (RELOAD, RELOAD-1, ..., 0),
       so RELOAD must be one less than the number of clocks per period. */
    SysTick->LOAD = (CPU_CLOCK_HZ / TICK_RATE_HZ) - 1UL;

    /* 4) Enable: processor clock source (CLKSOURCE bit set), interrupt enabled,
       counter started. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk |
                    SysTick_CTRL_ENABLE_Msk;
}