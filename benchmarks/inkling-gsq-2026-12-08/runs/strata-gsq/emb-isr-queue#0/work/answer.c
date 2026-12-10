#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    for (;;) {
        uint32_t sr = USART2->SR;

        if (sr & (USART_SR_PE | USART_SR_FE | USART_SR_NE | USART_SR_ORE)) {
            /* Error condition: read DR to clear the error flag(s) and keep draining. */
            (void)USART2->DR;
            continue;
        }

        if (!(sr & USART_SR_RXNE)) {
            break;
        }

        uint8_t byte = (uint8_t)USART2->DR;
        /* Non-blocking, ISR-safe send; returns pdFALSE if the queue is full (byte dropped). */
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
