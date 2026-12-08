#include "board.h"

/* PA5 is driven by MODER bits [11:10] (2 bits per pin, pin N -> bits [2N+1:2N]).
 * General-purpose output = 01b.
 *
 * Only those two bits may be touched: MODER covers all 16 pins, so a plain
 * assignment would reset every other pin of GPIOA to input mode. Therefore this
 * is a read-modify-write that clears bits [11:10] and then sets them to 01b,
 * leaving the other 15 pins' mode fields bit-identical to whatever they were.
 */
void pa5_output(void)
{
    const uint32_t mask = 3UL << (2u * 5u);   /* PA5 mode field: 0x00000C00 */

    uint32_t moder = GPIOA->MODER;            /* snapshot everything */
    moder &= ~mask;                           /* clear only PA5's 2 bits */
    moder |= 1UL << (2u * 5u);                /* set PA5 to 01b (output)   */
    GPIOA->MODER = moder;                     /* single 32-bit write */
}
