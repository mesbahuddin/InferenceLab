#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t woken = pdFALSE;

    /* Drain all bytes currently in the receive buffer */
    while (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */
        (void)xQueueSendFromISR(rx_queue, &byte, &woken);
    }

    /* Clear pending error flags (PE/FE/NE/ORE); an error read also
       clears them even when RXNE was not set */
    if (USART2->SR & (USART_SR_PE | USART_SR_FE | USART_SR_NE | USART_SR_ORE)) {
        (void)USART2->DR;
    }

    portYIELD_FROM_ISR(woken);
}
