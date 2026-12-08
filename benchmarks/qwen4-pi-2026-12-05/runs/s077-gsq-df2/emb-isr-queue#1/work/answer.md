# What is wrong with the handler

1. **`xQueueSend()` is not ISR-safe.** It is the task-level API and can block
   (it was given `portMAX_DELAY`, so it would block forever). Calling it from an
   interrupt either trips a FreeRTOS configASSERT or corrupts the queue/scheduler
   state. The ISR must use `xQueueSendFromISR()` and must never wait.

2. **`vTaskDelay(1)` inside an ISR is illegal.** `vTaskDelay` suspends the
   *calling* task, but the caller here is an interrupt context — it would delay
   whatever task happened to be interrupted, or fault. An ISR must not delay;
   if a context switch is needed, use `portYIELD_FROM_ISR()` with the
   `xHigherPriorityTaskWoken` flag from the FromISR call.

3. **No yield/deferred-switch handling.** If sending to the queue unblocks a
   higher-priority task, the ISR must request a context switch so it happens at
   interrupt exit (`portYIELD_FROM_ISR`).

4. **Overrun (ORE) is not handled.** If the receiver overruns, ORE stays set and
   RXNE handling can stall or deliver stale data. The handler now checks ORE,
   drains DR (which clears ORE along with the read), and drops the byte.

5. **Queue-full case ignored.** With `xQueueSendFromISR` a full queue simply
   returns `errQUEUE_FULL`; the handler drops the byte instead of blocking.

See `answer.c` for the corrected handler.

## Compile check

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" \
      -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o