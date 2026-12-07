# What is wrong with the handler

1. **`xQueueSend()` called from an ISR.** `xQueueSend()` is the task-level API; it can block (here with `portMAX_DELAY`) and must never be used in interrupt context. From an ISR you must use `xQueueSendFromISR()`, passing a `BaseType_t` "woken" flag.

2. **`vTaskDelay(1)` called from an ISR.** Delaying inside an interrupt handler is meaningless (there is no task to suspend) and illegal under FreeRTOS. The ISR must return immediately; if it unblocked a higher-priority task, it should request a yield with `portYIELD_FROM_ISR()`.

3. **No interrupt-clearing logic / no overrun handling.** RXNE is cleared by reading `SR` followed by reading `DR`, which the original code happens to do, but if an overrun (ORE) occurs the handler should still drain `DR` (it does, incidentally) and continue; the corrected version keeps the SR-read → DR-read sequence that clears both flags and comments the intent.

4. **No yield request.** Without `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`, a task unblocked by the ISR won't run until the next SysTick, adding unnecessary latency.

The corrected handler in `answer.c` uses `xQueueSendFromISR()`, drops the byte on queue-full instead of blocking, and ends with `portYIELD_FROM_ISR()`.