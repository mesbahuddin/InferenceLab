#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t higherPriorityTaskWoken = pdFALSE;

    /* Drain all bytes currently in the RX buffer. */
    while ((USART2->SR & USART_SR_RXNE) != 0UL) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */
        (void)xQueueSendFromISR(rx_queue, &byte, &higherPriorityTaskWoken);
    }

    /* Surface/report framing/parity/noise/overrun errors. */
    uint32_t sr = USART2->SR;
    if ((sr & USART_SR_PE) != 0UL || (sr & USART_SR_FE) != 0UL ||
        (sr & USART_SR_NE) != 0UL || (sr & USART_SR_ORE) != 0UL) {
        /* Error path (e.g. log/count); the data path above has already
           consumed the byte. Nothing blocking may be done in ISR context. */
    }

    portEND_SWITCHING_ISR(higherPriorityTaskWoken);
}
