#include "board.h"

/* Minimal critical-section helpers (the board.h stand-in does not provide the
 * CMSIS ones). On Cortex-M, PRIMASK bit disables all maskable interrupts. */
static inline uint32_t irq_save_disable(void)
{
    uint32_t primask;
    __asm volatile ("mrs %0, primask\n\t"
                    "cpsid i"
                    : "=r" (primask) :: "memory");
    return primask;
}

static inline void irq_restore(uint32_t primask)
{
    __asm volatile ("msr primask, %0" :: "r" (primask) : "memory");
}

/* Put PA5 into general-purpose output mode (MODER field value 01) using a
 * read-modify-write that only touches PA5's 2-bit field, leaving every other
 * pin's mode unchanged. The RMW runs inside a critical section so an interrupt
 * (or another task) that also modifies MODER cannot interleave and lose its
 * write. The final register update is a single 32-bit store, which the bus
 * performs atomically. */
void pa5_output(void)
{
    uint32_t primask = irq_save_disable();

    uint32_t moder = GPIOA->MODER;          /* read current modes          */
    moder &= ~(3UL << (5U * 2U));           /* clear PA5's field (bits 11:10) */
    moder |=  (1UL << (5U * 2U));           /* set it to 01 = GPIO output   */
    GPIOA->MODER = moder;                   /* write back                   */

    irq_restore(primask);
}