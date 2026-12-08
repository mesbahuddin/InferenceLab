# What is wrong with the original handler

1. **`xQueueSend` inside an ISR.** `xQueueSend` can block; the ISR-safe API is
   `xQueueSendFromISR`, which also requires a `BaseType_t *` "task woken" flag.

2. **`portMAX_DELAY` in an ISR.** An infinite block timeout inside an interrupt
   handler would hang the system the moment the queue is full. The FromISR
   variant never blocks — it returns `pdFAIL` if the queue is full (the byte is
   dropped, which is the right ISR behavior).

3. **`vTaskDelay(1)` inside an ISR.** Delaying/sleeping is illegal in interrupt
   context; it corrupts scheduler state or hangs. The ISR counterpart is to
   request a yield with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` (on
   Cortex-M this is also what the port's ISR exit does automatically, but the
   explicit call is portable and required by the port when a higher-priority
   task was woken).

4. **No error/overrun handling.** The handler only checks `RXNE`. If an overrun
   (`ORE`), framing (`FE`), noise (`NE`) or parity (`PE`) error occurs, the byte
   in `DR` is corrupt. The corrected handler reads `SR` once, reads `DR` (the
   SR→DR read sequence is what clears RXNE and ORE per the reference manual) and
   discards the byte when an error flag was set.

## Corrected handler

See `answer.c`. Compiles cleanly for Cortex-M4 with
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude`.