#include "board.h"

void pa5_output(void)
{
    /* Read-modify-write: set PA5 MODER field (bits 11:10) to 01,
       leave every other pin's mode unchanged. */
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2 * 5));
    moder |=  (1UL << (2 * 5));
    GPIOA->MODER = moder;
}