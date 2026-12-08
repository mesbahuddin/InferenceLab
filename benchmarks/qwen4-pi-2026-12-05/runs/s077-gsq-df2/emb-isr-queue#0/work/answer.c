#include "board.h"

void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* queue full: drop the byte rather than block forever in an ISR */
        }
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}