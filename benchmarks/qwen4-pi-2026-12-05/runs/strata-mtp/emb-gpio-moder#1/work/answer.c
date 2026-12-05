#include "board.h"

/*
 * Put PA5 into general-purpose output mode (MODER field value 01)
 * without disturbing any other pin's mode.
 *
 * MODER packs 2 bits per pin: PA5 uses bits [11:10].
 * We do a read-modify-write: clear the two bits, then set them to 01.
 */
void pa5_output(void)
{
    volatile uint32_t *moder = &GPIOA->MODER;
    uint32_t val = *moder;
    val &= ~(3UL << (2U * 5U)); /* clear bits [11:10] */
    val |=  1UL << (2U * 5U);   /* set field to 01 (general-purpose output) */
    *moder = val;
}