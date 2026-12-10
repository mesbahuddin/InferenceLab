# Issues found in the original handler

1. **`xQueueSend()` in interrupt context** — FreeRTOS cannot block (`portMAX_DELAY`) inside an ISR. This must be `xQueueSendFromISR()`, which is non-blocking and safe in interrupt context; it returns the woken-task flag separately.
2. **`vTaskDelay(1)` in interrupt context** — calling a blocking task API from an ISR is illegal and can crash/corrupt the scheduler. It must be removed.
3. **No task-yield** — after a send, the handler must request a context switch with `portYIELD_FROM_ISR()` / `portEND_SWITCHING_ISR()` using the woken-task flag, otherwise the receiving task may sit starved.
4. **Only one byte drained per interrupt** — the interrupt fires once per received byte; the handler should loop while `RXNE` is set and drain everything available.
5. **Error flags ignored** — PE/FE/NE/ORE are not handled; reading `DR` clears the error flags and keeps the loop converging.
6. Minor: the original drops the return value of the queue send and never deals with an overflowing queue. In the corrected version, a full queue simply drops a byte (`xQueueSendFromISR` returns `pdFALSE`), which is the expected non-blocking ISR behaviour.

# Corrected handler

See `answer.c`. Key points:

- Loop over `USART2->SR`: drain all bytes while `RXNE` is set.
- Clear error flags by reading `DR` when PE/FE/NE/ORE is set, then continue.
- Send each byte with `xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken)`.
- End with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to switch out if a higher-priority task was woken.
- No blocking APIs (`xQueueSend`, `vTaskDelay`) in ISR context.
