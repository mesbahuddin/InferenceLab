Compiles cleanly with the ARM cross-compiler. 

**What was wrong:**
1. `xQueueSend(..., portMAX_DELAY)` in an ISR — blocking queue APIs are not ISR-safe; `portMAX_DELAY` inside an interrupt would hang the system. Must use `xQueueSendFromISR`.
2. `vTaskDelay(1)` inside an ISR — you can't sleep in interrupt context.
3. No context switch requested — after `FromISR` calls that unblock a higher-priority task, you must call `portYIELD_FROM_ISR()`.

**Fix in `answer.c`:** read `DR` (which clears RXNE/ORE), send with `xQueueSendFromISR` passing a `woken` flag, and end with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`. The handler never blocks; a full queue simply drops the byte. Explanation is also included as comments at the top of `answer.c`.