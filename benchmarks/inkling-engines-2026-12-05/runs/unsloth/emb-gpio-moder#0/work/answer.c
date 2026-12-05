#include "board.h"

void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << 10)) | (1UL << 10);
}
