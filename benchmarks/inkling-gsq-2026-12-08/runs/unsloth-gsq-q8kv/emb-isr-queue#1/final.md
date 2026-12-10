Done. The corrected handler is in `answer.c` (compiles clean with `-Wall -Wextra`) and the explanation is in `answer.md`.

Key fixes over the original:
- **`xQueueSend()` + `portMAX_DELAY` in an ISR** → `xQueueSendFromISR()` (non-blocking ISR-safe API). The blocking call with `portMAX_DELAY` would hang the interrupt when the queue is full.
- **`vTaskDelay(1)` in an ISR** → removed (illegal in interrupt context); replaced with `portYIELD_FROM_ISR(woken)` so the task waiting on the queue actually runs.
- **Error flags** (PE/FE/NE/ORE) are now checked — SR is read once, DR is read to clear the flags, and a bad byte is not delivered to the queue.
- Byte is read once from DR and sent by value via `&byte`, with the woken-task state passed to `portYIELD_FROM_ISR`.