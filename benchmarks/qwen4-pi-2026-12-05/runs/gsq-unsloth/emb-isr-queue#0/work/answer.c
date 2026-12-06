#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* Handle receive-data-register not empty: reading DR clears RXNE. */
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR also clears ORE */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    /* Clear any error flags (ORE is cleared by the DR read above, but
       FE/NE/PE would otherwise keep re-triggering the interrupt). */
    if (USART2->SR & (USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        (void)USART2->DR;  /* read DR again to clear lingering error state */
    }

    /* Request a context switch if we unblocked a higher-priority task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}