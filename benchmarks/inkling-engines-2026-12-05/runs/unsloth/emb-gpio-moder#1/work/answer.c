#include "board.h"

void pa5_output(void)
{
    /* PA5 -> MODER bits [11:10]. Clear them, then set to 01 (output). */
    GPIOA->MODER = (GPIOA->MODER & ~(0x3u << 10)) | (0x1u << 10);
}
