# What's wrong with the original USART2 ISR

1. **Blocking queue send in an ISR.** `xQueueSend(rx_queue, &byte, portMAX_DELAY)`
   can block forever if the queue is full, and blocking is illegal inside an
   interrupt context — the scheduler can't context-switch from an ISR. The
   ISR-safe variant `xQueueSendFromISR()` must be used; it never blocks.

2. **`vTaskDelay(1)` in an ISR.** `vTaskDelay()` suspends the *current task*,
   which doesn't exist inside an ISR. It corrupts scheduler state and serves no
   purpose here; remove it entirely.

3. **No context-switch request.** `xQueueSendFromISR()` reports (via the
   `pxHigherPriorityTaskWoken` out-parameter) whether sending the byte made a
   higher-priority task runnable. The handler must call
   `portYIELD_FROM_ISR()` at the end so that switch happens at ISR exit rather
   than when a waiting task is starved until the next tick.

4. Minor: the flag-clearing itself was actually OK — on STM32, reading `SR`
   followed by reading `DR` clears RXNE (and also ORE when set). The corrected
   handler keeps that ordering; overrun simply means the stale byte gets queued,
   which a producer/consumer can tolerate, but an explicit `USART_SR_ORE`
   check could drop it if desired.

## Corrected handler

See `answer.c`:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR; /* reading DR clears RXNE */
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```