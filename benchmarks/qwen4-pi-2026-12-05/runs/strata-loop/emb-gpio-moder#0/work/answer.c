#include "board.h"

/* Set PA5 to general-purpose output (MODER = 01) without affecting any
 * other pin's mode. Each pin occupies 2 bits in MODER (2 bits per pin,
 * PA5 -> bits [11:10]). We do a read-modify-write so only those two bits
 * change. */
void pa5_output(void)
{
    const uint32_t shift = 2u * 5u;              /* bit offset for pin 5 */
    GPIOA->MODER = (GPIOA->MODER & ~(3u << shift))  /* clear PA5 field */
                   | (1u << shift);                  /* set 01: output */
}