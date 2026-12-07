# What's wrong with the handler

1. **`xQueueSend` in an ISR** — it is the task-safe, blocking API; it can block forever
   (`portMAX_DELAY`) inside interrupt context. The ISR-safe variant is `xQueueSendFromISR`.

2. **`vTaskDelay(1)` in an ISR** — delays are meaningless/illegal in interrupt context.
   If the intent was to let the queue-consuming task run immediately, the correct mechanism
   is `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` after `xQueueSendFromISR`.

3. **No context-switch request** — if sending wakes a higher-priority task, the ISR must
   trigger a yield via `portYIELD_FROM_ISR` so the switch happens at ISR exit, not later.

4. **Error flags not handled** — if ORE (overrun) or FE/NE/PE is set, data is lost or bad.
   The SR flags are cleared by the SR read followed by the DR read; the handler checks for
   these and discards the byte instead of enqueueing corrupt data.

5. **Minor: status read not captured** — reading `SR` once into a local keeps the flag check
   consistent; reading DR clears RXNE (on STM32F4, reading SR then DR is also the sequence
   that clears ORE).

The corrected handler is in `answer.c` and compiles cleanly with the given command.