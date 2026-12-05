#include "board.h"

void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}