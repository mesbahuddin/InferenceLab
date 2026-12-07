#include "board.h"

/*
 * Corrected USART2 receive interrupt handler for FreeRTOS on Cortex-M4.
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* RXNE plus any of the line-status error flags clear on a DR read. */
    if (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
        uint8_t byte = (uint8_t)USART2->DR; /* single read clears RXNE and all error flags */

        /* Deliver the byte only if no framing/noise/parity/overrun error occurred. */
        if ((sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) == 0UL) {
            if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
                /* Queue full: drop the byte; blocking is illegal in an ISR. */
            }
        }
    }

    /* Request a context switch if we unblocked a higher-priority task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}