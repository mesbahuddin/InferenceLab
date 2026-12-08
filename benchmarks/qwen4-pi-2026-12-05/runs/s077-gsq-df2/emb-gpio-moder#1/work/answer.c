#include "board.h"

void pa5_output(void)
{
    /* MODER uses 2 bits per pin: PA5 -> bits [2*5+1 : 2*5] = bits 11:10.
     * Read-modify-write so other pins' mode fields are untouched:
     * clear the PA5 field, then set it to 01 (general-purpose output). */
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2U * 5));   /* clear bits 11:10 */
    moder |=  (1UL << (2U * 5));   /* set PA5 field to 01 */
    GPIOA->MODER = moder;
}