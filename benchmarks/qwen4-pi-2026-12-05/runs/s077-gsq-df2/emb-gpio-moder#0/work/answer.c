#include "board.h"

void pa5_output(void)
{
    /* MODER: 2 bits per pin; PA5 -> bits [11:10], value 01 = general-purpose output. */
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2u * 5));        /* clear PA5 field only */
    moder |=  (1UL << (2u * 5));        /* set 01 (output) */
    GPIOA->MODER = moder;
}