#include "board.h"

void pa5_output(void)
{
    /* Clear both mode bits of the PA5 field (MODER[11:10]) */
    GPIOA->MODER &= ~(3UL << (5 * 2));
    /* Set both bits to 01 (general-purpose output) */
    GPIOA->MODER |= (1UL << (5 * 2));
}