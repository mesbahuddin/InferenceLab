#include "board.h"

/* PA5 mode field in MODER: pin 5 -> bits [11:10]. Write 01 (general-purpose
 * output) via read-modify-write so no other pin's mode is touched. */
void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << (5 * 2))) | (1UL << (5 * 2));
}