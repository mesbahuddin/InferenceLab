#include "board.h"

void pa5_output(void)
{
    /* PA5 uses MODER bits [11:10]. Set them to 01 (general-purpose output)
     * via read-modify-write so no other pin's mode is disturbed. */
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2U * 5U))) | (1UL << (2U * 5U));
}