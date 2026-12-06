# What's wrong with the handler

1. **`xQueueSend()` inside an ISR.** It is a blocking/task-level API. Blocking forever (`portMAX_DELAY`) in an interrupt handler hangs the system if the queue is ever full, and FreeRTOS forbids calling non-`FromISR` APIs from interrupt context. The correct call is `xQueueSendFromISR()`, passing a `BaseType_t *` woken flag.

2. **`vTaskDelay(1)` inside an ISR.** You cannot block or sleep in an interrupt handler; it delays the entire interrupt, stalls every other interrupt of equal/higher priority, and corrupts tick handling. Nothing like this belongs in the handler.

3. **No yield request after waking a task.** If `xQueueSendFromISR()` unblocks a higher-priority task, the ISR must request a context switch via `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` on exit, otherwise the woken task runs late.

4. **No overrun (ORE) handling.** On a Cortex-M4 USART, if the ORE flag is set, the RXNE interrupt can keep firing and starve the main loop / waste cycles. Reading `DR` clears ORE, but it's good practice to check/clear it explicitly.

# Corrected handler

See `answer.c`. Key points: use `xQueueSendFromISR`, remove the delay entirely, propagate the woken flag to `portYIELD_FROM_ISR`, and clear the overrun error.