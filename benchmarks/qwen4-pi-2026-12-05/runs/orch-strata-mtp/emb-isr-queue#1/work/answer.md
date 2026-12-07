# USART2 RX ISR Fix

## Bugs in the original handler

1. **`xQueueSend(..., portMAX_DELAY)` called from an ISR.** This is a blocking,
   task-context API. An ISR can never block; calling it from an ISR trips a
   FreeRTOS `configASSERT` and can corrupt the scheduler state.
   **Fix:** use `xQueueSendFromISR()`, the ISR-safe variant that never blocks —
   if the queue is full, the byte is simply dropped.

2. **`vTaskDelay(1)` called from an ISR.** `vTaskDelay` blocks the "current
   task"; from an ISR there is no current task to block, so it is illegal and
   would corrupt/abort the scheduler.
   **Fix:** remove the delay entirely — ISRs must never block.

3. **No context-switch request.** Even with a FromISR send, if the send
   unblocked a higher-priority receiver task, the switch would otherwise wait
   until the next tick, adding latency.
   **Fix:** pass a `higher_priority_task_woken` flag to `xQueueSendFromISR`
   and call `portYIELD_FROM_ISR(higher_priority_task_woken)` at the end of the
   handler so the yield happens (if needed) before exiting the interrupt.

4. **Overrun (ORE) and other error flags not handled.** On STM32F4, when ORE
   is set with RXNEIE enabled, the RX interrupt keeps firing; the error flags
   (ORE/NE/FE/PE) are cleared only by the prescribed sequence: read **SR**
   followed by a read of **DR**.
   **Fix:** read `SR` first, then loop draining `DR` while RXNE or any error
   flag is set. Each `DR` read clears RXNE and the error flags, terminating the
   interrupt storm. Bytes received with framing/parity/noise errors (NE/FE/PE)
   are discarded rather than queued.

## Additional notes

- **Interrupt priority:** the USART2 NVIC priority must be numerically
  `>= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. logically equal or
  lower priority). FreeRTOS `...FromISR` APIs are only legal from interrupts
  at or below that threshold; a numerically lower (more urgent) priority than
  that threshold would make `xQueueSendFromISR`/`portYIELD_FROM_ISR` illegal
  (configASSERT in vPortValidateInterruptPriority, or silent kernel corruption).
- **Queue sizing / drops:** with `xQueueSendFromISR`, a full queue drops the
  incoming byte. Size `rx_queue` for the worst-case burst (e.g. several FIFO
  entries' worth), and optionally keep a drop counter incremented when the
  send does not return `pdPASS` to detect data loss.
- **High baud rates:** a byte-per-interrupt handler can still be too slow at
  high baud. Prefer DMA with a circular buffer, or use the IDLE-line interrupt
  combined with DMA to process received blocks rather than single bytes.