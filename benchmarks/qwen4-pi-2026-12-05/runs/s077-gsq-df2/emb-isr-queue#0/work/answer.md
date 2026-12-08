# What's wrong with the handler

1. **`xQueueSend(rx_queue, &byte, portMAX_DELAY)` in an ISR.** This is the task-level (blocking) API. It can block indefinitely (`portMAX_DELAY`), and blocking is illegal inside an interrupt on FreeRTOS/Cortex-M: there is no task context to suspend, the scheduler can't safely switch tasks, and blocking forever in an ISR hangs the whole system. The ISR-safe equivalent is `xQueueSendFromISR()` with a `woken` flag.

2. **`vTaskDelay(1)` in an ISR.** `vTaskDelay` is a task function that blocks the calling task; calling it from interrupt context is undefined/illegal (it tries to remove the interrupted task from the delay list and yield in a way the ISR doesn't support). An ISR should never delay. Its only legitimate scheduler interaction is requesting a context switch via `portYIELD_FROM_ISR()`.

3. **No deferred context switch.** If sending to the queue unblocks a higher-priority task, the ISR must tell the scheduler via the `xHigherPriorityTaskWoken` flag and `portYIELD_FROM_ISR()` so the switch happens before the ISR exits.

## Corrections

- Use `xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken)`.
- Remove `vTaskDelay(1)`.
- Call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end of the handler.
- Handle the queue-full case explicitly (drop the byte) instead of waiting — you can't wait in an ISR.

Reading `USART2->DR` clears RXNE, so the read itself is correct and the handler exits when the flag clears.