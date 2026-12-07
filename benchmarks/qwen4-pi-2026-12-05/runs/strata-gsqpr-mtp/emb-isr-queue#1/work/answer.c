#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* RXNE: read DR to consume the byte and clear the flag.
     * The SR->DR read sequence also clears any error flags (PE/FE/NE/ORE)
     * that accompanied the received byte. */
    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;

        /* Never call the blocking xQueueSend() from an ISR. Use the
         * FromISR variant and note whether a task was woken. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full: the byte is dropped, but the ISR must not stall. */
            configASSERT(pdFALSE); /* optional: flag the dropped byte */
        }
    }

    /* Clear IDLE (if enabled) and any leftover ORE: same SR-read/DR-read
     * sequence. If RXNE was set above, DR was already read, so a second
     * read clears the remaining flags without side effects. */
    if (sr & (USART_SR_IDLE | USART_SR_ORE)) {
        (void)USART2->SR;
        (void)USART2->DR;
    }

    /* Request a context switch if a higher-priority task was woken. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}