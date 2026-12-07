#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;      /* read current value */
    moder &= ~(3UL << (2 * 5));         /* clear PA5's 2-bit MODER field (read-modify-write, other bits untouched) */
    moder |= (1UL << (2 * 5));          /* set field to 01 = general-purpose output */
    GPIOA->MODER = moder;               /* write back */
}