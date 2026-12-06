#include "board.h"

void pa5_output(void)
{
    /* PA5 occupies MODER bits [11:10] (2 bits per pin, pin N -> bits [2N+1:2N]).
     * Read-modify-write so only PA5's field changes; all other pins keep
     * their current mode. MODER is volatile, so the read/write hits hardware. */
    const uint32_t mask = 3UL << (2 * 5);   /* bits 11:10 */
    GPIOA->MODER = (GPIOA->MODER & ~mask) | (1UL << (2 * 5)); /* field = 01: output */
}