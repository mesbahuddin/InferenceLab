#include "board.h"

void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
}
