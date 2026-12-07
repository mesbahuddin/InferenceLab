#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    /* Receive-data-register not empty: read the byte (the DR read also
     * happens to complete the SR-then-DR clearing sequence on success). */
    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;

        /* ORE alongside RXNE means an *earlier* byte was lost because DR
         * was not read in time; the byte now sitting in DR is still valid.
         * Only PE/FE/NE indicate that the byte in DR itself is corrupt. */
        if (sr & (USART_SR_PE | USART_SR_FE | USART_SR_NE)) {
            /* Byte arrived with a framing / noise / parity error.
             * Drop it rather than push corrupted data into the queue.
             * Reading DR above already cleared the error flags. */
        } else {
            /* Overrun may or may not be set: if ORE is set, at least one
             * byte was lost, but this one is good, so queue it anyway. */
            BaseType_t woken = pdFALSE;
            if (xQueueSendFromISR(rx_queue, &byte, &woken) != pdPASS) {
                /* Queue full: drop the byte. The ISR must never block,
                 * so we simply discard the incoming sample. */
            }
            /* If woken == pdTRUE a higher-priority task unblocked;
             * request the context switch below. */
            portYIELD_FROM_ISR(woken);
        }
    }
    else if (sr & (USART_SR_ORE | USART_SR_IDLE | USART_SR_FE |
                   USART_SR_NE | USART_SR_PE)) {
        /* Error flag set with no data ready (typically an overrun that came
         * in while we were already handling an error).  On the STM32F4 the
         * error flags are cleared by the sequence: read SR, then read DR.
         * We already read SR above, so read DR now (dummy read).  This both
         * clears the flags and acknowledges the last received byte, so the
         * RXNE interrupt cannot keep re-firing. */
        (void)USART2->DR;
    }
}