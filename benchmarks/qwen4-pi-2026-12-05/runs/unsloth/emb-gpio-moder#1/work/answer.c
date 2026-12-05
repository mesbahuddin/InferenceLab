#include "board.h"

/* Put PA5 into general-purpose output mode (MODER field = 01) without
 * disturbing any other pin.
 *
 * MODER packs 2 bits per pin, so PA5 occupies bits [11:10] (2 * 5 .. 2 * 5 + 1).
 * A plain read-modify-write is used: read MODER, clear only the PA5 field with
 * a mask, OR in the new value 01, and write the result back. Because every other
 * bit is preserved from the read, no other pin's mode changes. MODER is a single
 * 32-bit register accessed with aligned 32-bit loads/stores, so no other pin's
 * mode can be corrupted by the access itself.
 */
void pa5_output(void)
{
    const uint32_t moder_mask  = 3UL << (2U * 5U); /* bits [11:10] select PA5 */
    const uint32_t moder_value = 1UL << (2U * 5U); /* field value 01 = general-purpose output */

    uint32_t moder = GPIOA->MODER;
    GPIOA->MODER = (moder & ~moder_mask) | moder_value;
}