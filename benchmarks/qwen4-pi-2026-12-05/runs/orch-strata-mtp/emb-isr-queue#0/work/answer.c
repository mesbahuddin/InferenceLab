#include "board.h"

/* Diagnostics counters, updated only from the ISR. */
volatile uint32_t usart2_rx_dropped = 0; /* bytes lost because the queue was full */
volatile uint32_t usart2_rx_errors = 0;  /* framing/noise/parity/overrun error events */

/*
 * Fixed USART2 RX handler.
 * - Uses xQueueSendFromISR (never the blocking xQueueSend in an ISR).
 * - No vTaskDelay or any other blocking call.
 * - Drains RXNE and clears ORE/FE/NE/PE by reading SR then DR each iteration.
 * - Requests a context switch if a task was woken.
 * Note: this ISR must run at or below FreeRTOS max syscall interrupt priority
 * (NVIC priority numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY).
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR; /* single SR read; DR read clears RXNE + error flags */

    while (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        /* Reading DR after SR clears RXNE and (with the SR read) the error flags. */
        uint8_t byte = (uint8_t)USART2->DR;

        if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
            usart2_rx_errors++;
            if (sr & (USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
                /* Corrupt byte (framing/noise/parity): discard, do not queue. */
            } else {
                /* ORE alone: the received byte in DR is still valid, push it. */
                if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
                    usart2_rx_dropped++; /* queue full: count the loss */
                }
            }
        } else if (sr & USART_SR_RXNE) {
            /* Normal receive. */
            if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
                usart2_rx_dropped++; /* queue full: count the loss */
            }
        }

        /* Re-read SR so we keep going while any RX/error flag is still set. */
        sr = USART2->SR;
    }

    /* Yield only if waking a task made a higher-priority task ready. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}