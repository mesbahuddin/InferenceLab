#include "board.h"

/*
 * Configure PA5 as a general-purpose output (MODER[11:10] = 01).
 *
 * MODER uses 2 bits per pin: pin n occupies bits [2n+1 : 2n].
 * PA5 -> bits [11:10].  Output mode = 01 => bit11=0, bit10=1.
 *
 * Read-modify-write clears only PA5's two bits then sets them to 01,
 * leaving every other pin's mode untouched.
 */
void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2u * 5));   /* clear bits [11:10] */
    moder |=  (1UL << (2u * 5));   /* set bits [11:10] = 01 (output) */
    GPIOA->MODER = moder;
}