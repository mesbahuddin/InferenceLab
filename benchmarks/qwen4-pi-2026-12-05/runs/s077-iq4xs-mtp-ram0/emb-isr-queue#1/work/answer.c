#include "board.h"

/*
 * Corrected USART2 receive interrupt handler.
 *
 * Bugs in the original:
 *  1. xQueueSend() is a task-level API that can block. It must never be
 *     called from an interrupt handler; it can corrupt the scheduler state
 *     or hang. Use xQueueSendFromISR() instead.
 *  2. vTaskDelay(1) inside an ISR is illegal (it can block / trigger a
 *     context switch from interrupt context) and is completely unnecessary
 *     anyway.
 *  3. If a task is unblocked by the queue send, the ISR must request a
 *     context switch and call portYIELD_FROM_ISR()/portEND_SWITCHING_ISR()
 *     before exiting so the higher-priority task runs.
 *  4. (Robustness) Only RXNE is handled; error flags (ORE, etc.) are not
 *     cleared, which can leave the interrupt pending forever. Reading DR
 *     clears RXNE, so the handler is fine on the happy path, but clearing
 *     ORE as well prevents lockups when the overrun flag is set.
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */

        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full or allocation problem: byte is dropped.
             * Real code could count overruns here. */
        }
    }

    /* Clear overrun error (ORE is cleared by the SR read + DR read above
     * on this path; the extra read guards the case where ORE was set). */
    if (USART2->SR & USART_SR_ORE) {
        (void)USART2->DR;
    }

    /* Request a context switch if the send unblocked a task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}