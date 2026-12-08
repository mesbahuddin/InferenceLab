Done. Compiles cleanly with `-Wall -Wextra` for cortex-m4.

**Bugs in the original handler** (explained in `answer.md`, corrected in `answer.c`):

1. **`xQueueSend(..., portMAX_DELAY)` in an ISR** — task-level blocking API; an ISR must use `xQueueSendFromISR()` with zero wait (drop the byte if the queue is full).
2. **`vTaskDelay(1)` in an ISR** — you can't block a nonexistent "task" inside interrupt context; it corrupts scheduler state.
3. **No yield request** — if a send unblocks a higher-priority task, the handler must call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.
4. **No error-flag handling** — an overrun (`ORE`) silently stops further RXNE interrupts and stalls reception; the fix clears errors with a dummy DR read when RXNE isn't set (when RXNE *is* set, reading DR clears both RXNE and ORE).