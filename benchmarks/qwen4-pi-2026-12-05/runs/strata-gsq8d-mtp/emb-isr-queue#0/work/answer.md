# What was wrong

The handler mixes task-level (blocking) FreeRTOS calls into an interrupt
service routine:

1. **`xQueueSend(rx_queue, &byte, portMAX_DELAY)`** — the blocking queue
   send may not be called from an ISR. With `portMAX_DELAY` it would try to
   block forever inside interrupt context, which is undefined behaviour
   (and typically deadlocks or corrupts the scheduler). The ISR-safe
   `xQueueSendFromISR()` must be used instead.

2. **`vTaskDelay(1)`** — a task delay is illegal inside an ISR. An ISR must
   never delay; if you need to "give up the CPU", the correct mechanism in
   an ISR is `portYIELD_FROM_ISR()`, which only switches if a higher-priority
   task was woken.

3. **Missing context switch** — when `xQueueSendFromISR()` unblocks a task
   that has higher priority than the interrupted task, the ISR must request
   a context switch via `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.
   The original code does none of this.

4. **Overrun flag (ORE)** — if an overrun occurs, the ORE flag stays set and
   the interrupt remains pending forever. The corrected handler reads DR
   (after SR) to clear it. Note that reading DR is itself what clears RXNE,
   so the byte must be consumed whenever RXNE is set.

# Corrected handler

See `answer.c`. It uses `xQueueSendFromISR()`, removes `vTaskDelay`, asserts
the send result, requests a yield only when a higher-priority task was
woken, and clears a pending overrun condition.