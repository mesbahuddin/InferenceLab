#include "board.h"

void USART2_IRQHandler(void)
{
    BaseType_t woken = pdFALSE;
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        /* ISR must use the FromISR API with a non-blocking wait;
           passing portMAX_DELAY to xQueueSend would block forever in an ISR. */
        (void)xQueueSendFromISR(rx_queue, &byte, &woken);
    } else if (sr & (USART_SR_PE | USART_SR_FE | USART_SR_NE | USART_SR_ORE)) {
        /* Error flags are cleared by reading DR (SR must be read first);
           discard the byte rather than deliver garbage. */
        (void)USART2->DR;
    }

    /* Let the task that was waiting on the queue run. vTaskDelay is not
       allowed from an ISR; the yield is the correct way to schedule it. */
    portYIELD_FROM_ISR(woken);
}
