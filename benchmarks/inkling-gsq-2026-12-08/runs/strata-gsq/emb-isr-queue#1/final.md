Done. The corrected handler is in `answer.c` and compiles cleanly for cortex-m4 (`-Wall -Wextra`, no warnings).

**What was wrong:**
1. `xQueueSend(..., portMAX_DELAY)` — a blocking call with infinite timeout inside an ISR; must use `xQueueSendFromISR(..., &woken)` instead.
2. `vTaskDelay(1)` — illegal in interrupt context; replaced by `portYIELD_FROM_ISR(woken)` at the end of the handler.
3. Only one byte was drained per interrupt; reading DR clears RXNE, so the handler now loops until RXNE is clear.

`answer.md` documents the changes. Note: the queue send still fails silently if the queue is full (no blocking possible in ISR) — the error flag from `xQueueSendFromISR` is intentionally not asserted here to avoid a crash in ISR context.