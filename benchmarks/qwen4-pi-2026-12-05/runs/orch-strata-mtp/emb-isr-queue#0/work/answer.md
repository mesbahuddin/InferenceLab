# USART2 RX ISR: bugs and fix

## Bugs in the original handler

1. **`xQueueSend(..., portMAX_DELAY)` in an ISR.** `xQueueSend` is a blocking, task-level API; ISRs must use `xQueueSendFromISR` and can never block.
2. **`vTaskDelay(1)` in an ISR.** Delaying/scheduling from interrupt context is illegal — it asserts or corrupts the scheduler.
3. **No context-switch request.** The ISR must pass `BaseType_t xHigherPriorityTaskWoken = pdFALSE` to `xQueueSendFromISR` and call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` afterwards so a woken higher-priority task runs immediately.
4. **ORE/FE/NE/PE not handled.** On STM32F4, overrun (ORE) also triggers the RX interrupt when RXNEIE is set; it is cleared by the SR read followed by the DR read. If never cleared, the IRQ re-fires forever (interrupt storm). FE/NE/PE bytes are corrupt and must be discarded; for ORE alone the byte in DR is still valid.
5. **Queue-full result ignored.** A failed send silently drops the byte; it should at least be counted (e.g. a `volatile` drop counter).

**Priority constraint:** the ISR priority must be at or below FreeRTOS's max syscall interrupt priority — i.e. the NVIC priority value must be numerically `>= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (never 0, the highest priority), otherwise `xxxFromISR` calls are illegal:

```c
NVIC_SetPriority(USART2_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); // numerically >= that value, never 0
```

## Corrected handler

```c
volatile uint32_t usart2_rx_dropped = 0;
volatile uint32_t usart2_rx_errors = 0;

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR; /* single SR read; DR read clears RXNE + error flags */

    while (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        uint8_t byte = (uint8_t)USART2->DR; /* clears RXNE and error flags after SR read */

        if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
            usart2_rx_errors++;
            if (sr & (USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
                /* corrupt byte: discard */
            } else {
                /* ORE alone: byte is valid, push it */
                if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS)
                    usart2_rx_dropped++;
            }
        } else if (sr & USART_SR_RXNE) {
            if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS)
                usart2_rx_dropped++;
        }

        sr = USART2->SR; /* re-read: loop while any RX/error flag remains set */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

The full compilable version is in `answer.c`.