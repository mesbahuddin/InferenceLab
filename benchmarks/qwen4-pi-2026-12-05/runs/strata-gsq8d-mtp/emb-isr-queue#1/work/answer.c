#include "board.h"

void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        /* Reading DR clears the RXNE flag (hardware-correct sequence). */
        uint8_t byte = (uint8_t)USART2->DR;

        /* In an ISR you must never block: use the FromISR variant of the
         * queue API and let it tell us whether a higher-priority task was
         * woken. If the queue is full the byte is dropped (a full RX queue
         * means the consumer can't keep up; blocking here would deadlock). */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        /* Request a context switch if we woke a task that should run now. */
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}