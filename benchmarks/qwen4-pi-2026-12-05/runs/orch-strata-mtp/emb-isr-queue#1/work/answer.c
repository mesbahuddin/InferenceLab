#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t higher_priority_task_woken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* Drain all pending data; also handles ORE/NE/FE/PE, which are
       cleared by the SR read above followed by a DR read. */
    while (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
        uint8_t byte = (uint8_t)USART2->DR;   /* clears RXNE and error flags */

        if ((sr & (USART_SR_NE | USART_SR_FE | USART_SR_PE)) == 0U) {
            /* ISR-safe, never blocks. If the queue is full the byte is dropped. */
            (void)xQueueSendFromISR(rx_queue, &byte, &higher_priority_task_woken);
        }
        sr = USART2->SR;
    }

    /* No vTaskDelay here: ISRs must never block. Request a context switch
       if sending unblocked a higher-priority task. */
    portYIELD_FROM_ISR(higher_priority_task_woken);
}