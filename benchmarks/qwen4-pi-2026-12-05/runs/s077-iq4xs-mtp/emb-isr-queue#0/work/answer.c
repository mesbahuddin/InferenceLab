#include "board.h"

/*
 * Problems with the original handler:
 *
 * 1. xQueueSend() with portMAX_DELAY is a blocking call and must never be
 *    used inside an interrupt service routine. If the queue is full the CPU
 *    would "block" forever inside the ISR. Use xQueueSendFromISR() instead,
 *    which never blocks and returns immediately.
 *
 * 2. vTaskDelay() must never be called from an ISR - there is no task
 *    context to suspend, so it corrupts the scheduler / hangs the system.
 *    It serves no purpose in an ISR anyway and is simply removed.
 *
 * 3. The return value of the ISR-safe send is ignored. If sending the item
 *    unblocked a higher-priority task, a context switch is required. The
 *    woken flag must be passed to portYIELD_FROM_ISR() at the end of the ISR.
 *
 * 4. (Robustness) The ORE (overrun) flag is not checked. On overrun, the
 *    same read of SR followed by DR clears both RXNE and ORE, but if ORE is
 *    set the byte read is stale. Reading DR handles clearing either way;
 *    checking ORE explicitly avoids queueing garbage is optional, and here
 *    the SR-then-DR read order is kept (that ordering itself clears flags).
 */

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR; /* reading DR clears RXNE */
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}