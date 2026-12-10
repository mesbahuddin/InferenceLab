Done. The corrected handler in `answer.c` (compiles cleanly with the given command) and an explanation in `answer.md`.

Key fixes:
- `xQueueSend(..., portMAX_DELAY)` in an ISR → `xQueueSendFromISR()` (non-blocking, ISR-safe) with a woken-task flag
- Removed `vTaskDelay(1)` — illegal in interrupt context
- Added `portYIELD_FROM_ISR(woken)` so the receiving task is actually scheduled
- Loop drains all bytes while `RXNE` is set instead of handling one
- Handle PE/FE/NE/ORE error flags by reading `DR` (clears them) so the loop converges

Note: if `rx_queue` is full, `xQueueSendFromISR` returns `pdFALSE` and the byte is dropped — that's the correct behaviour for a non-blocking ISR; sizing the queue and draining task promptly is the application's responsibility.