# What was wrong

1. **`xQueueSend` is illegal in an ISR.** It may block up to `portMAX_DELAY`, which is not allowed in interrupt context and immediately trips FreeRTOS (`xQueueSend` asserts / corrupts the scheduler). Use `xQueueSendFromISR` instead.
2. **`vTaskDelay(1)` in the ISR.** You cannot block/sleep inside a handler — it blocks the scheduler and is not permitted in ISR context. Removing it entirely: the handler should return promptly.
3. **Only one byte was processed per interrupt.** Any additional bytes sitting in the receive register were left behind; the ISR should drain the RX buffer (loop on `RXNE`).
4. **No context-switch/yield.** After `xQueueSendFromISR` fills the queue, it tells us whether a higher-priority task became unblocked (`woken`). We must call `portYIELD_FROM_ISR(woken)` so the scheduler runs the woken task; otherwise the task would not be scheduled until the next interrupt.
5. **Error flags were never handled.** PE/FE/NE/ORE are still set after we exit (a receive with parity/framing/noise/overrun error leaves them behind and they must be cleared by reading `DR`).

# Corrected handler

`answer.c` drains all queued bytes via `xQueueSendFromISR`, clears pending error flags by reading `DR`, and yields to the scheduler with `portYIELD_FROM_ISR`. It compiles for the target (verified with the CubeCLT arm-none-eabi-gcc).
