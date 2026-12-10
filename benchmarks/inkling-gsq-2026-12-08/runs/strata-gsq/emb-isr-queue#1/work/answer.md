# Corrected USART2 RX ISR

Problems in the original handler:

1. `xQueueSend(rx_queue, &byte, portMAX_DELAY)` — blocking call with an infinite timeout
   inside an ISR. FreeRTOS API functions that can wait (`xQueueSend`, `xQueueReceive`,
   etc.) must never be called from interrupt context. The correct call is
   `xQueueSendFromISR(rx_queue, &byte, &woken)`, which is non-blocking and reports
   whether it woke a task.
2. `vTaskDelay(1)` — task scheduling/delay is only legal from task context, not from an
   ISR. This would hang/crash the scheduler. When a task is woken by the ISR, the
   correct pattern is to pass a `woken` flag to `xQueueSendFromISR` and call
   `portYIELD_FROM_ISR(woken)` at the end of the handler.
3. Only a single byte was read per interrupt even if more were available. Reading
   DR clears RXNE, so the handler should loop and drain the RX FIFO while RXNE is set.

Result: fixed handler (see answer.c) that drains pending bytes using
`xQueueSendFromISR` and yields at ISR exit via `portYIELD_FROM_ISR`. Compiles cleanly
with `-Wall -Wextra` for cortex-m4.
