#include "board.h"

void pa5_output(void)
{
    /* Pin 5 owns MODER bits 11:10; set them to 01 (output) without touching others. */
    GPIOA->MODER &= ~(0x3u << 10);
    GPIOA->MODER |=  (0x1u << 10);
}
