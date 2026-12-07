#include "board.h"

/*
 * Corrected USART2 receive ISR.
 * Rules: never block, use the FromISR queue API, drop bytes when the
 * queue is full, clear the error flags on *every* path where they are
 * set, and request a context switch only if a higher-priority task was
 * unblocked.
 */
void USART2_IRQHandler(void)
{
    /* Reading SR, then DR, is the access sequence that clears RXNE and
     * the error flags (ORE/NE/FE/PE). We read SR once here and act on
     * whichever of the relevant bits is set. */
    uint32_t sr = USART2->SR;

    /* Error bits other than ORE mean the byte in DR is corrupt. ORE just
     * means an *earlier* byte was lost while this one sits in DR, so the
     * byte in DR itself is still valid. Collect the "byte is bad" flags
     * separately from the flag-clearing path. */
    const uint32_t error_bits = USART_SR_ORE | USART_SR_NE |
                                USART_SR_FE  | USART_SR_PE;

    if (sr & USART_SR_RXNE) {
        /* A byte is waiting: read DR to clear RXNE and, together with
         * the SR read above, ORE/NE/FE/PE if they were set. */
        uint8_t byte = (uint8_t)USART2->DR;

        /* NE/FE/PE mean this particular byte was corrupted on the wire,
         * so do NOT deliver it to the consumer as good data — dropping
         * it (this branch does nothing but consume it) is correct.
         * ORE only signals that a prior byte was lost; the byte in DR
         * is intact, so it is delivered normally. */
        const uint32_t byte_corrupt = sr & (USART_SR_NE | USART_SR_FE | USART_SR_PE);

        if (!byte_corrupt) {
            BaseType_t woken = pdFALSE;
            /* Interrupt-safe queue send, bounded time (no blocking). */
            if (xQueueSendFromISR(rx_queue, &byte, &woken) != pdPASS) {
                /* Queue full: drop this byte and return promptly. */
            }
            /* Ask the scheduler to switch if a higher-priority task unblocked. */
            portYIELD_FROM_ISR(woken);
        }
        /* The DR read above has already cleared RXNE and any of the
         * error flags that were set alongside it. */
    } else if (sr & error_bits) {
        /* We entered with an error flag set but RXNE clear — e.g. DR was
         * already read elsewhere between the flag being set and this ISR
         * running. We must still perform the SR->DR sequence so the error
         * flag is cleared; otherwise, with RXNEIE enabled, the interrupt
         * re-fires forever. The byte in DR is stale/already consumed, so
         * we discard it (there is no fresh, valid data to deliver). */
        (void)USART2->DR;
    }
}