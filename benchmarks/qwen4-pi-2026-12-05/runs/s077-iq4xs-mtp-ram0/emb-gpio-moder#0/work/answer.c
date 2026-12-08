#include "board.h"

/*
 * Set PA5 to general-purpose output mode (MODER = 01 for pins 5,
 * i.e. bit field MODER[11:10]) without touching any other pin's mode.
 *
 * Each MODER entry is 2 bits per pin, so PA5 lives in bits 11:10.
 * We only need a read-modify-write on those two bits.
 */
void pa5_output(void)
{
    /* Bits [11:10] select PA5; clear them, then write 01 (output). */
    GPIOA->MODER = (GPIOA->MODER & ~0xC00UL) | 0x400UL;
}