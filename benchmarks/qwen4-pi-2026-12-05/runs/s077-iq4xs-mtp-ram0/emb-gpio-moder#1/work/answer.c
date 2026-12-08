#include "board.h"

void pa5_output(void)
{
    /* Read-modify-write: clear PA5's 2-bit MODER field (bits 11:10), then
     * set it to 01 (general-purpose output). Other pins are untouched. */
    uint32_t moder = GPIOA->MODER;
    moder &= ~(3UL << (2U * 5U));  /* clear bits [11:10] */
    moder |=  (1UL << (2U * 5U));  /* set MODER5 = 01 */
    GPIOA->MODER = moder;
}