#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        /* Reading DR clears RXNE; the read also serves as the DR access. */
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}