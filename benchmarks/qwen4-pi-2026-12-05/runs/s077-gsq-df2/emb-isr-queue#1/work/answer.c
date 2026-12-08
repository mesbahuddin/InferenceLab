#include "board.h"

void USART2_IRQHandler(void)
{
    /* Handle overrun: read SR then DR clears ORE (and RXNE). */
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_ORE) {
        /* Overrun: incoming byte was lost. Discard DR and continue. */
        (void)USART2->DR;
        return;
    }

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;  /* Reading DR clears RXNE. */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        /* ISR-safe queue send; never block in an interrupt. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full (e.g. consumer stalled): drop the byte rather than spin. */
        }

        /* Request a context switch if we unblocked a higher-priority task. */
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}