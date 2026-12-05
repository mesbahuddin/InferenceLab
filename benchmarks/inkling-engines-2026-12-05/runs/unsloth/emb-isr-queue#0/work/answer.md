# What was wrong

The original handler ran entirely inside an interrupt context, where blocking is forbidden:

1. `xQueueSend(rx_queue, &byte, portMAX_DELAY)` — the blocking queue API. Called from an ISR it
   waits indefinitely (portMAX_DELAY) and can never return, stalling the interrupt/system.
   The ISR-safe variant is `xQueueSendFromISR()`, which never blocks.
2. `vTaskDelay(1)` — yielding/delaying a task inside an ISR is not legal; you cannot suspend
   the interrupted task's context from here. Delaying the ISR only wastes time and can
   corrupt the scheduler state.
3. No context-switch request: a task woken by the queue send needs `portYIELD_FROM_ISR()`
   (or `portEND_SWITCHING_ISR()`) to actually yield to it; without it the woken task may not
   run promptly.

# Fix

Read the received byte, send it with `xQueueSendFromISR()`, and call
`portYIELD_FROM_ISR(woken)` so the scheduler switches to the woken task from the ISR epilogue.

The `xQueueSendFromISR` call itself returns pdFAIL if the queue is full; the byte is then lost,
which is expected behavior for an ISR (the handler must not block to wait for space). If loss is
unacceptable, use a larger queue or a dedicated ring buffer.
