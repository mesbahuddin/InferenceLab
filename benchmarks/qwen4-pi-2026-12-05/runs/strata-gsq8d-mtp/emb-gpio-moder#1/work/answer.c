#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;      /* read current mode for all pins */
    moder &= ~(3UL << (2 * 5));         /* clear PA5's 2-bit field (bits 11:10) */
    moder |=  (1UL << (2 * 5));         /* set it to 01 = general-purpose output */
    GPIOA->MODER = moder;               /* write back, other pins untouched */
}