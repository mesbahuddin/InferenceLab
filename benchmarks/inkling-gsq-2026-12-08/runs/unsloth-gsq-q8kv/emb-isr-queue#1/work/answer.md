# What is wrong with the original handler

1. **`xQueueSend(rx_queue, &byte, portMAX_DELAY)` in an ISR.** `xQueueSend` is the blocking (task) API. In an interrupt context it cannot block; `portMAX_DELAY` means "wait forever for space", which would hang the interrupt / system when the queue is full. The correct call from an ISR is `xQueueSendFromISR()`, which never blocks.
2. **`vTaskDelay(1)` in an ISR.** `vTaskDelay()` is a task-level call and is illegal inside an interrupt; it can corrupt the scheduler. It is also useless — the point of the receive interrupt is to wake the task waiting on the queue, not to make the handler wait.
3. **No scheduling of the waiting task.** After sending the byte, the original code never yields to the task waiting on `rx_queue`. The correct mechanism is the `portYIELD_FROM_ISR()` / `portEND_SWITCHING_ISR()` pattern: `xQueueSendFromISR()` returns in `woken` whether a task was woken, and the yield lets it run.
4. **No error handling.** The original ignored PE / FE / NE / ORE. These are cleared by reading DR (after SR), so the corrected handler reads DR to clear the flags and does not forward a bad byte to the queue.

# Corrected handler

See `answer.c`. Key points:
- Read `SR` once.
- If `RXNE`, read `DR` and send it with `xQueueSendFromISR(..., &woken)` (non-blocking; return value ignored, so a full queue drops the byte instead of hanging).
- Else if an error flag is set, read `DR` to clear it and discard the data.
- Call `portYIELD_FROM_ISR(woken)` at the end to schedule the waiting task if one was woken.

Note: the queue can still fill; the handler does not wait for space in an ISR. If drops must be prevented, enlarge the queue or have a task drain it promptly.
