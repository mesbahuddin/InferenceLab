#include "board.h"

/* Set PA5 to general-purpose output mode.
 *
 * Each pin owns 2 bits in MODER (pin n -> bits [2n+1 : 2n]), so PA5 is
 * bits [11:10]. To make the mode 01 while leaving all other pins' modes
 * unchanged, we do a read-modify-write that clears only bits [11:10]
 * (mask 3 << 10) and then sets bit 10 (value 01 << 10):
 *
 *   MODER = (MODER & ~(3 << 10)) | (1 << 10)
 *
 * This is safe here because the GPIO clock is already on (the register is
 * writable) and this function is called at init time; if it were ever
 * called concurrently with other MODER writers (e.g. ISRs or FreeRTOS
 * tasks), the RMW would need to be protected by a critical section or
 * task lock.
 */
void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2U * 5U))) | (1UL << (2U * 5U));
}