#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t woken = pdFALSE;

    /* Drain all pending bytes; reading DR clears RXNE. */
    while (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSendFromISR(rx_queue, &byte, &woken);
    }

    /* Yield to the woken task at the end of the ISR instead of delaying. */
    portYIELD_FROM_ISR(woken);
}
