#include "board.h"

void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* Reading DR clears RXNE */

        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        BaseType_t status = xQueueSendFromISR(rx_queue, &byte,
                                              &xHigherPriorityTaskWoken);
        configASSERT(status == pdPASS);       /* Queue send from ISR must not block/fail */

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }

    /* If an overrun error occurred, clear it (read SR then DR) so the
       interrupt does not stay pending. DR has already been read above if
       RXNE was set, so we only need to handle the ORE flag when RXNE is
       clear. */
    if (sr & USART_SR_ORE) {
        (void)USART2->DR;  /* Sequence read of SR then DR clears ORE */
    }
}