#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    /* Overrun: ORE set means received data was lost. Reading SR then DR
     * (which happens below in either path) clears it. Do not enqueue. */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        (void)USART2->DR;   /* clear error flags and RXNE if set */
        return;
    }

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;  /* reading DR clears RXNE */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        /* ISR-safe queue send; never use the blocking xQueueSend in an ISR. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            configASSERT(pdFALSE);  /* queue full: drop byte (or handle) */
        }

        /* Request a context switch if we woke a higher-priority task. */
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}