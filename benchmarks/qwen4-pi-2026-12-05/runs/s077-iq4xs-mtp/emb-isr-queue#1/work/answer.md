# What is wrong with the handler

1. **Blocking queue send in an ISR.** `xQueueSend(rx_queue, &byte, portMAX_DELAY)` is
   the task-level API and `portMAX_DELAY` would block forever in interrupt context.
   ISRs must use `xQueueSendFromISR()` with a zero wait (it simply fails if the
   queue is full; the byte is dropped).

2. **`vTaskDelay(1)` in an ISR.** `vTaskDelay()` blocks the *current* task; there is
   no task to block inside an interrupt handler. On most ports it corrupts the
   scheduler state or triggers an assert. The only thing an ISR may do here is ask
   for a yield if a queue send unblocked a higher-priority task, via
   `portYIELD_FROM_ISR()`.

3. **No yield request.** If `xQueueSendFromISR()` unblocks a higher-priority task,
   the ISR must request a context switch so that task runs before returning.

4. **No error handling.** The handler only checks `RXNE`. On an overrun (`ORE`),
   the receiver stops producing RXNE interrupts and can stall permanently, so the
   error flags must be cleared (by a DR read) so reception can continue.
   Reading DR when RXNE is set clears both RXNE and ORE automatically.

# The fix

`answer.c` uses `xQueueSendFromISR()` with `pdFALSE` woken tracking, drops the byte
if the queue is full, clears error flags via a dummy DR read when RXNE is not set,
and ends with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.