#include "board.h"

void pa5_output(void)
{
    /* Read-modify-write to change only the MODER field for PA5.
     * PA5 occupies bits [11:10] of MODER; write 01 (general-purpose output).
     * Other pins' fields are preserved by the mask. */
    const uint32_t field_mask = 3UL << (2U * 5U);           /* bits [11:10] */
    GPIOA->MODER = (GPIOA->MODER & ~field_mask) | (1UL << (2U * 5U));
}