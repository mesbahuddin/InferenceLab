#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* SR read then DR read clears RXNE/ORE */

        if (!(sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))) {
            /* ISR-safe queue send: never block, no portMAX_DELAY. */
            (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        }
        /* On an error flag the byte read from DR is corrupt, so discard it;
         * the SR read + DR read sequence has already cleared the flags. */
    }

    /* Yield if the send unblocked a task with priority >= the interrupted task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}