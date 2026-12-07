#include "board.h"

/* Put PA5 into general-purpose output mode (MODER[11:10] = 01) using a
 * read-modify-write so that no other pin's MODER field is touched.
 * Each pin owns 2 bits of MODER; PA5 uses bits [11:10]. */
void pa5_output(void)
{
    const uint32_t pin_mask = 3UL << (2U * 5U);          /* bits 11:10 */
    GPIOA->MODER = (GPIOA->MODER & ~pin_mask) | (1UL << (2U * 5U));
}