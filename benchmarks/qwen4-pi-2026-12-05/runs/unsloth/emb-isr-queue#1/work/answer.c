#include "board.h"

/*
 * Corrected USART2 receive interrupt handler.
 *
 * Problems in the original handler:
 *  1. It calls xQueueSend() from an interrupt context. FreeRTOS queue APIs
 *     that can block (xQueueSend with a non-zero timeout) are not
 *     ISR-safe; portMAX_DELAY inside an ISR would hang the system.
 *     In an ISR you must use the "FromISR" variant: xQueueSendFromISR().
 *  2. It calls vTaskDelay(1) inside the ISR. You cannot delay in an ISR;
 *     the call is meaningless and, on some ports, illegal.
 *  3. It never requests a context switch after unblocking a higher-priority
 *     task waiting on the queue, so the waiting task is not run until the
 *     next tick. The woken flag must be passed to
 *     portYIELD_FROM_ISR()/portEND_SWITCHING_ISR().
 *  4. Reading DR clears RXNE (and, once read, ORE), so the single read of
 *     DR is the correct way to service the interrupt; no extra flag
 *     clearing is needed for RXNE.
 */

void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* read clears RXNE and ORE */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        /* If the queue is full this byte is dropped, which is the best we
         * can do in an ISR; the ISR must never block. */

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}