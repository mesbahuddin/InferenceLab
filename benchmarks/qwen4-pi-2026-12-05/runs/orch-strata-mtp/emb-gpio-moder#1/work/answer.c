#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (5U * 2U));   /* clear MODER5[1:0] */
    moder |=  (1UL << (5U * 2U));   /* 01 = general-purpose output */
    GPIOA->MODER = moder;
}