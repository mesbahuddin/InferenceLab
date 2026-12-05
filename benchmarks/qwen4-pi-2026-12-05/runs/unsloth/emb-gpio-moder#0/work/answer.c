#include "board.h"

/* Put PA5 into general-purpose output mode (MODER field = 01) using a
 * read-modify-write that touches only PA5's 2-bit field, leaving every
 * other pin's mode untouched. Called from a single context, so no lock
 * is needed around the access. */
void pa5_output(void)
{
    GPIOA->MODER |= (1UL << (5U * 2U));
}