#include "board.h"

/* Byte-drop counter: lets the application notice that the consumer task
   could not keep up and the ring buffer filled up. */
static volatile uint32_t rx_dropped_bytes;

uint32_t USART2_GetDroppedBytes(void)
{
    return rx_dropped_bytes;
}

void USART2_IRQHandler(void)
{
    const uint32_t sr = USART2->SR;
    const BaseType_t error_bits = (BaseType_t)(USART_SR_ORE | USART_SR_NE |
                                               USART_SR_FE  | USART_SR_PE);

    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint8_t byte;

    /* Nothing for us to do (e.g. only TC/TXE or IDLE is enabled elsewhere). */
    if ((sr & (USART_SR_RXNE | error_bits)) == 0UL) {
        return;
    }

    /* One read of DR consumes the received character and clears RXNE;
       when an error flag is also set, the SR+DR pair clears ORE/NE/FE/PE
       as well, so the interrupt cannot re-enter forever. */
    byte = (uint8_t)USART2->DR;

    if ((sr & error_bits) != 0) {
        /* Framing / noise / parity / overrun: this byte is not trustworthy,
           drop it instead of pushing garbage into the queue. */
        rx_dropped_bytes++;
    } else {
        /* Queue send from ISR context only, with an explicit "no wait":
           an ISR must never block. */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full: consumer is too slow. Drop, don't spin or block. */
            rx_dropped_bytes++;
        }
    }

    /* Ask the scheduler to run a newly-unblocked higher-priority task
       before returning to the interrupted context. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}