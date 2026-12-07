#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* RXNE: byte received. Reading DR (below) clears RXNE. */
    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;

        /* ISR-safe queue send. The task-level xQueueSend() may block
         * (portMAX_DELAY) and must never be called from an ISR. If the
         * queue is full, drop the byte instead of stalling the handler. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full: byte is lost, reception continues. */
        }

        /* ORE: overrun occurred (previous byte was overwritten before it
         * was read). The DR read above is what clears ORE, since SR was
         * read first, so the error condition is recovered automatically.
         * Optionally count the loss here. */
    }
    /* Any other RXNE-path source cannot occur; other flags (TC, TXE,
     * IDLE, PE/FE/NE) either have no interrupt enabled or are cleared by
     * their own sequences. No further action needed. */

    /* If the send unblocked a task of priority >= this handler's context,
     * request a context switch now. This replaces the illegal
     * vTaskDelay(1) call: ISRs must return immediately. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}