Done. Compiles cleanly for cortex-m4 with `-Wall -Wextra` (no warnings).

## What was wrong

The original handler is fundamentally broken because it uses **task-level FreeRTOS APIs inside an interrupt**:

1. **`xQueueSend(rx_queue, &byte, portMAX_DELAY)`** — this is the blocking task API. With `portMAX_DELAY` it would block forever inside an ISR (which can't block at all); at minimum it trips a `configASSERT` or corrupts scheduler state. The ISR-safe alternative is `xQueueSendFromISR()`.

2. **`vTaskDelay(1)` in an ISR** — illegal. There is no "task" to delay inside an interrupt; it would suspend whatever task was interrupted or fault. The correct pattern is `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.

3. **No context-switch request** — if the queue send wakes a higher-priority task, the ISR must flag it so the switch happens at interrupt exit.

4. **No overrun (ORE) handling** — a stalled consumer can cause an overrun; the corrected handler detects ORE, drains `DR` (which clears it), and drops the byte.

5. **Queue-full not handled** — `xQueueSendFromISR` returns `errQUEUE_FULL`; the corrected version drops the byte instead of retrying or blocking.

## Files

- `answer.c` — corrected handler: reads `SR`, handles ORE, sends via `xQueueSendFromISR`, drops on full queue, yields via `portYIELD_FROM_ISR`.
- `answer.md` — explanation of each bug.