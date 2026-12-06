# Bugs in the original handler

1. **`xQueueSend` used in an ISR.** The standard `xQueueSend` can block (it waits for queue space) and is not safe to call from an interrupt context. FreeRTOS provides `xQueueSendFromISR` specifically for ISR usage. It never blocks; if the queue is full it simply returns `pdFAIL`.

2. **`vTaskDelay(1)` called from an ISR.** `vTaskDelay` is a task-level API that suspends the calling task for a number of ticks. It is completely illegal in an interrupt handler and would likely trigger a fault or corrupt the kernel state. It serves no purpose here and must be removed.

3. **Missing context-switch yield.** After `xQueueSendFromISR`, if the send woke a higher-priority task waiting on the queue, the `woken` flag is set to `pdTRUE`. You must call `portYIELD_FROM_ISR(woken)` at the end of the ISR so that the kernel can perform a context switch to the newly-ready task.