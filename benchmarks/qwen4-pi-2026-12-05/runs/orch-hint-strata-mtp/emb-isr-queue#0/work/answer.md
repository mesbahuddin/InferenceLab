# Bugs in the original USART2_IRQHandler and their fixes

Original:

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSend(rx_queue, &byte, portMAX_DELAY);
        vTaskDelay(1);
    }
}
```

## Bugs found

1. **`xQueueSend()` used inside an ISR.**
   The task-space API `xQueueSend()` may block and is not safe to call from an
   interrupt context under FreeRTOS. If the queue is full it would block the
   CPU inside the ISR, hanging the system.
   **Fix:** use `xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken)`,
   the ISR-legal variant, which never blocks. If the queue is full the byte is
   dropped (the return value is checked and `configASSERT`-style misuse avoided).

2. **`portMAX_DELAY` (infinite blocking timeout).**
   Even conceptually wrong in an ISR — an interrupt handler must not wait
   indefinitely (or at all) for a resource.
   **Fix:** eliminated; `xQueueSendFromISR` takes no timeout and returns
   immediately with `errQUEUE_FULL` if the queue cannot accept the item.

3. **`vTaskDelay(1)` called inside an ISR.**
   `vTaskDelay()` is a task API; calling it from an interrupt context is
   illegal (it tries to move the current task into the Blocked state). It is
   also pointless here: the ISR has no task context to delay, and blocking in
   an ISR would stall all interrupt handling.
   **Fix:** removed entirely. The ISR does its work and returns.

4. **No deferred context switch after unblocking a task.**
   `xQueueSendFromISR` can make a higher-priority task ready. Without asking
   the port for a yield, that task would not run until the next tick/systick —
   adding up to a full tick of latency to the received data.
   **Fix:** pass `&xHigherPriorityTaskWoken` to the send call and finish with
   `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`, which performs the pending
   context switch at ISR exit if needed.

5. **USART error flags not handled (ORE/NE/FE/PE).**
   The handler only tests `RXNE`. If an overrun, noise, framing, or parity
   error occurs, the received byte is garbage and must not be queued; on
   STM32, leaving the error status unacknowledged can also stall the receive
   path (with ORE set, further RXNE events are effectively lost).
   **Fix:** the handler checks `RXNE` together with `SR_ORE | SR_NE |
   SR_FE | SR_PE`. A single read of `DR` (which both variants of the code do)
   clears RXNE and all these error flags, so the interrupt condition is always
   cleared, preventing an interrupt storm. The byte is enqueued only when no
   error flag was set; corrupted bytes are discarded.

6. **Register read of `SR` done as a bare volatile read in the condition.**
   Minor robustness issue: snapshotting `SR` once into a local avoids the
   flag changing between test and action and keeps the RXNE test and the
   error test consistent with the same DR read.
   **Fix:** `uint32_t sr = USART2->SR;` used for all tests.

## Corrected handler

See `answer.c`. It compiles cleanly with
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`
(zero errors, zero warnings).