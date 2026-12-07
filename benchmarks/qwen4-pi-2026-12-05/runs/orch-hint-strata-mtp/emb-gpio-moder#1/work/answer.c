#include "board.h"

void pa5_output(void)
{
    /* PA5 -> MODER bits [11:10]; set to 01 (general-purpose output) */
    const uint32_t shift = 5U * 2U;          /* 10 */
    const uint32_t mask  = 3UL << shift;     /* clear only PA5's field */
    GPIOA->MODER = (GPIOA->MODER & ~mask) | (1UL << shift);
}