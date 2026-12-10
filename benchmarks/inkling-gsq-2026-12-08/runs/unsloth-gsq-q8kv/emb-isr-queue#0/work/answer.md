# Issues found in the original handler

1. **`xQueueSend()` in ISR context** — FreeRTOS's `xQueueSend` is a blocking task API. In an interrupt it must be replaced with the ISR-safe `xQueueSendFromISR()`.
2. **`vTaskDelay(1)` in the ISR** — delaying in interrupt context is illegal (it asserts/breaks the scheduler). It must be removed entirely.
3. **Missing ISR return convention** — the original never performs the "end of ISR" switch; it must pass the woken flag to `portEND_SWITCHING_ISR()` (via `portYIELD_FROM_ISR()`) so the scheduler knows a higher-priority task may have been woken.
4. **Single byte read** — RXNE can be set while the queue/interrupt latency causes more bytes to arrive; the handler must loop until the RX buffer is drained.
5. **Error flags ignored** — PE/FE/NE/ORE are never checked; the corrected handler inspects them (and leaves the error-handling hook in place, without blocking calls).

# Corrected handler

See `answer.c`. It drains RXNE with `xQueueSendFromISR`, records the woken task, leaves hooks for error flags, and calls `portEND_SWITCHING_ISR(woken)` before returning.
