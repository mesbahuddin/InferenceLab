#include "board.h"

/*
 * USART2 receive interrupt handler for FreeRTOS on Cortex-M4.
 *
 * Problems in the original version:
 *
 *  1. It calls a blocking API from interrupt context. xQueueSend(..., portMAX_DELAY)
 *     can block forever inside the ISR: the ISR has no stack of its own to park on,
 *     it never gets a tick, and nothing else can drain the queue while the ISR is
 *     stuck inside it -> guaranteed deadlock the first time the queue fills.
 *     The ISR variant xQueueSendFromISR() must be used instead, and it must never
 *     be given a block time.
 *
 *  2. It calls vTaskDelay(1). Delaying is meaningless (and illegal) in an ISR:
 *     the scheduler does not run there, so it either does nothing useful or
 *     corrupts the tick/scheduler state. It also adds 1 tick of latency per byte
 *     and, worse, keeps the interrupt level raised far longer than needed.
 *
 *  3. It never asks for a deferred context switch. If xQueueSendFromISR() unblocks a
 *     higher-priority task waiting on rx_queue, portYIELD_FROM_ISR() must be called at
 *     the end of the ISR, otherwise that task runs late (after the ISR returns, or
 *     possibly much later) breaking real-time expectations.
 *
 *  4. It only looks at RXNE and ignores the error flags (ORE, NE, FE, PE). On a
 *     Cortex-M USART a stuck ORE flag with RXNEIE enabled produces an interrupt
 *     storm / lost data: overruns are only cleared by the SR+DR read sequence, and a
 *     framed/parity/noise error means the received byte is garbage yet is still
 *     pushed onto the queue. Errors must be detected, the SR/DR read sequence used to
 *     clear them, and corrupt bytes discarded.
 *
 *  5. Reading DR clears RXNE, so the read must happen exactly once per interrupt and
 *     be unconditional once the flag is seen (no early return that would leave a flag
 *     set and re-trigger the interrupt forever). The queue-full case is detected via
 *     the FromISR return value rather than by blocking.
 */

/* Bytes dropped because the consumer could not keep up. */
volatile uint32_t usart2_rx_dropped = 0;
/* Interrupts where a framing/noise/parity/overrun error was seen. */
volatile uint32_t usart2_rx_errors = 0;

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;          /* single, consistent snapshot */
    uint32_t rxne = sr & USART_SR_RXNE;
    uint32_t errs = sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE);

    /* Nothing for us (e.g. TXE/TC/IDLE caused the interrupt): do not touch DR. */
    if (!rxne && !errs) {
        return;
    }

    /* The one DR read clears RXNE and the ORE flag; SR and DR are volatile so this
     * read happens exactly once and in order after the SR read. */
    uint8_t byte = (uint8_t)USART2->DR;

    if (errs) {
        /* Framing / noise / parity / overrun: this byte cannot be trusted.
         * Discard it and just make sure the flags are cleared. */
        usart2_rx_errors++;
        return;
    }

    if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
        /* Queue full: drop the byte, do NOT block in the ISR. */
        usart2_rx_dropped++;
    }

    /* Run the unblocked higher-priority task before leaving the ISR. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

/* Optional sanity check at init time (not part of the ISR). */
void usart2_rx_queue_init_check(void)
{
    configASSERT(rx_queue != NULL);
}