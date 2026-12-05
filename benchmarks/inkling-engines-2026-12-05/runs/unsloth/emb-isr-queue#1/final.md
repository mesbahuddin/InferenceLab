Done. `answer.c` compiles cleanly for cortex-m4 (`COMPILE_OK`).

Key issues found and fixed in the original handler:

1. **`xQueueSend` in an ISR** — blocks up to `portMAX_DELAY`, illegal in interrupt context. Replaced with `xQueueSendFromISR`.
2. **`vTaskDelay(1)` in an ISR** — blocking inside an ISR is not permitted. Removed.
3. **Single-byte processing** — the original handled only one byte per interrupt; the corrected one loops on `RXNE` to drain the receive buffer.
4. **No scheduler yield** — `xQueueSendFromISR` reports whether a task was woken; `portYIELD_FROM_ISR(woken)` is now called so the woken task runs.
5. **Error flags (PE/FE/NE/ORE) never cleared** — reading `DR` clears them; now done as a separate branch for the case where `RXNE` was clear but an error was pending.

Files: `answer.c` (corrected handler) and `answer.md` (explanation).