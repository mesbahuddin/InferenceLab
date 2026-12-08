# What's wrong with the handler

1. **`xQueueSend()` is used inside an ISR.** It is the task-level queue API and can block (with `portMAX_DELAY` it definitely can). Calling it from interrupt context corrupts scheduler state or hangs. The ISR-safe variant is `xQueueSendFromISR()`.

2. **`vTaskDelay(1)` inside an ISR.** Delaying/sleeping is illegal in interrupt context (it would try to switch tasks from an ISR) and serves no purpose here anyway.

3. **No yield request.** `xQueueSendFromISR()` reports via a ` BaseType_t *` whether it unblocked a task that is now the highest-priority ready task. The ISR must call `portYIELD_FROM_ISR()` (or `portEND_SWITCHING_ISR()`) at the end so that switch happens at interrupt exit. The original code never requests one.

4. **Error-flag handling (robustness).** Only RXNE is checked. If the overrun flag (ORE) gets set (e.g., queue send fails or bytes arrive faster than they're drained), it isn't cleared and the peripheral can stay in an error state / keep the interrupt pending. Reading DR (after the SR read) clears ORE.

## The fix

See `answer.c`: use `xQueueSendFromISR()` with a `xHigherPriorityTaskWoken` flag, drop `vTaskDelay`, clear ORE if set, and finish with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.

Note: with a queue, blocking isn't needed — if the queue is full the ISR simply drops the byte (a counter could be incremented for diagnostics) rather than deadlocking the interrupt.