#include "board.h"

/*
 * Corrected USART2 receive interrupt handler for FreeRTOS on Cortex-M4.
 *
 * - ISR-safe queue API (xQueueSendFromISR) with deferred yielding via
 *   portYIELD_FROM_ISR / portEND_SWITCHING_ISR.
 * - No blocking calls (xQueueSend with portMAX_DELAY, vTaskDelay) in ISR.
 * - Reads SR then DR so the flag is cleared by the hardware, and all RXNE
 *   bytes are drained.
 * - Receive errors (overrun, framing, noise, parity) are cleared by the
 *   same SR-read/DR-read sequence; the corrupted byte is simply discarded
 *   so the receiver can keep running (and ORE stops blocking further RX).
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    uint32_t sr = USART2->SR;

    /* RXNE: received byte waiting in DR. The SR-read followed by the DR-read
     * below is the hardware sequence that clears RXNE and any accompanying
     * error flags (essential for ORE: while ORE is set the peripheral stops
     * signalling new bytes). */
    if ((sr & USART_SR_RXNE) != 0UL) {
        uint8_t byte = (uint8_t)USART2->DR;

        /* Overrun / framing / noise / parity: the byte just read is not
         * valid data, so drop it instead of queueing garbage. */
        if ((sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) != 0UL) {
            (void)byte; /* discarded intentionally; error flags now cleared */
        } else if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full: drop the byte rather than blocking the ISR. */
        }
    }

    /* Request a context switch if sending from the ISR unblocked a task
     * with priority >= the interrupted task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}