#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR; /* reading DR also clears RXNE (and ORE if set) */

        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full or byte dropped: count/inspect as needed. */
        }
    }

    /* If an overrun occurred, ORE stays set while RXNE keeps triggering;
       DR has just been read above, which clears the error, but guard anyway. */
    if (USART2->SR & USART_SR_ORE) {
        (void)USART2->DR;
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}