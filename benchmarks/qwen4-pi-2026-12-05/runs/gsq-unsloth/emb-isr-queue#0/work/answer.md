# What was wrong with the handler

1. **`xQueueSend(..., portMAX_DELAY)` inside an ISR.** `xQueueSend` is the task-safe API: it can block forever waiting for queue space. Blocking is illegal in an interrupt context, so using it with `portMAX_DELAY` can hang the system or corrupt kernel state. The ISR-safe API is `xQueueSendFromISR`, which never blocks.

2. **`vTaskDelay(1)` inside an ISR.** `vTaskDelay` suspends the calling task and switches to another task. Doing that from interrupt context is undefined behavior — there is no "task" to delay, and it will corrupt the scheduler state. An ISR should never delay or yield directly.

3. **No deferred context switch.** If sending to the queue unblocks a higher-priority task, the ISR must request a context switch using `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` (aka `portEND_SWITCHING_ISR`) at the end, so the switch happens when the ISR returns instead of inside the interrupt.

4. **Error flags not handled.** On STM32, an overrun (ORE) sets and, combined with RXNEIE enabled, can cause the interrupt to keep firing. Reading `DR` clears RXNE (and ORE is cleared by the same SR/DR read sequence), but other error flags (FE/NE/PE) should be checked and cleared to avoid an interrupt storm.

The corrected handler in `answer.c` uses `xQueueSendFromISR`, tracks `xHigherPriorityTaskWoken`, clears error flags, and performs a deferred yield with `portYIELD_FROM_ISR`.