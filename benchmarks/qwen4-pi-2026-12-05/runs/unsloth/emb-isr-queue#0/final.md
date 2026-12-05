Compiles cleanly with no warnings.

## Summary

I found three bugs in the USART2 receive ISR — all caused by using **task-context** FreeRTOS calls inside an **interrupt handler**:

1. **`vTaskDelay(1)`** — Illegal in an ISR. It can only be called from a task and will corrupt scheduler state. It also serves no purpose here since the byte is already queued.

2. **`xQueueSend(...)`** — The blocking, task-only API. ISRs must use the `FromISR` variant (`xQueueSendFromISR`), which never blocks.

3. **`portMAX_DELAY`** — Tells FreeRTOS to wait forever, which is wrong for an ISR (must never block). The ISR variant doesn't take a wait time; instead it needs a `BaseType_t *` "woken" flag.

**The fix** (`answer.c`):
- Replaced `xQueueSend` with `xQueueSendFromISR`, passing a `xHigherPriorityTaskWoken` flag.
- Removed `vTaskDelay` entirely.
- Added `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to request a context switch only when a higher-priority task was woken by the send.

The `DR` read still clears the `RXNE` flag, so the interrupt is acknowledged correctly. Verified it compiles clean (`-Wall -Wextra`, zero warnings) for the Cortex-M4 target. Explanation is in `answer.md`.