#include "board.h"

/*
 * Corrected USART2 receive interrupt handler.
 *
 * Problems in the original:
 *  1. xQueueSend() is a blocking API and must never be called from an ISR.
 *     The ISR-safe version is xQueueSendFromISR().
 *  2. vTaskDelay() must never be called from an ISR (it can block / is
 *     undefined in interrupt context); it also served no purpose here.
 *  3. No context switch is requested after waking a higher-priority task,
 *     so the woken task would not run until the next SysTick.
 *     Use portYIELD_FROM_ISR()/portEND_SWITCHING_ISR().
 *  4. Error flags (ORE, and PE/FE/NE) are never handled. On overrun (ORE),
 *     RXNE stays set and further interrupts storm; the flags must be
 *     cleared by the standard SR read then DR read sequence (which also
 *     clears RXNE).
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* Reading SR then DR clears RXNE and the error flags. */
    if (sr & USART_SR_RXNE) {
        if (sr & (USART_SR_ORE | USART_SR_PE | USART_SR_FE | USART_SR_NE)) {
            /* Line error: discard the corrupted byte and keep receiving. */
            (void)USART2->DR;
        } else {
            uint8_t byte = (uint8_t)USART2->DR;
            (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        }
    }

    /* Request a context switch if a task was woken (e.g. full queue
       receiver now has room). */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}