#include "board.h"

/* Put pin PA5 into general-purpose output mode (MODER field = 01)
 * without disturbing any other pin's mode bits. */
void pa5_output(void)
{
    /* PA5 corresponds to MODER bits [11:10] (2 bits per pin, pin n -> bits 2n+1:2n).
     * Read-modify-write: clear both PA5 mode bits, then set the field to 01
     * (output). Other pins' bits are preserved regardless of PA5's previous value. */
    GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
}