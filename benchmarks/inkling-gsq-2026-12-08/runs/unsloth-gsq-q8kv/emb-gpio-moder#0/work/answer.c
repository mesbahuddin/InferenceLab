#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;
    moder &= ~(0x3u << (5 * 2));   /* clear PA5 MODER field */
    moder |=  (0x1u << (5 * 2));   /* 01 = general-purpose output */
    GPIOA->MODER = moder;
}
