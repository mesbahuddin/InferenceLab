Done. The handler compiled cleanly (`-Wall -Wextra`, no warnings) for Cortex-M4.

**Files written:**
- `answer.c` — corrected handler
- `answer.md` — explanation

**Three bugs in the original handler:**

1. **`xQueueSend(..., portMAX_DELAY)` in an ISR** — that's the blocking, task-level API; blocking inside an interrupt is illegal (FreeRTOS `configASSERT` fires) and with `portMAX_DELAY` a full queue would hang the handler forever. Fixed with `xQueueSendFromISR(rx_queue, &byte, &woken)`; a full queue now just drops the byte (right policy for an RX overrun).

2. **`vTaskDelay(1)` in an ISR** — there is no task context to delay from; it would corrupt scheduler state/crash. Removed entirely (it had no legitimate purpose here anyway).

3. **No deferred context switch** — if the send wakes a higher-priority task blocked on `rx_queue`, the scheduler must run it as soon as the ISR exits. Added `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` using the `woken` flag from `xQueueSendFromISR`.

The RXNE-test-then-read-DR sequence was already correct (reading `DR` clears RXNE by hardware), so that part was kept.