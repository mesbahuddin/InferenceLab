#include "board.h"

void pa5_output(void)
{
    /* PA5 field in MODER is bits 10..11 (2 bits per pin, 5*2 = 10). */
    GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
}
