#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* RXNE: received byte ready. Reading DR clears RXNE and, via a read of
     * SR afterwards, error flags. */
    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;

        /* Never use the blocking API in an ISR. xQueueSendFromISR with a
         * zero timeout just drops the byte if the queue is full. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full / no room: drop the byte (optionally count the
             * overrun here for diagnostics). */
        }
    }

    /* Error conditions: clear the error source by a DR read. Overrun is the
     * important one on a receive path: while ORE is set no further RXNE can
     * be asserted, so the receiver would stall forever if we ignored it. */
    if ((sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) &&
        !(sr & USART_SR_RXNE)) {
        (void)USART2->DR; /* clear error flags (RXNE not set, so byte discarded safely) */
    } else {
        /* ORE set together with RXNE: the byte in DR is still valid;
         * the RXNE branch above already read DR, clearing ORE as well. */
    }

    /* Request a context switch if sending unblocked a higher-priority task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}