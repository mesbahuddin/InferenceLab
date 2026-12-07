# Bugs in the original USART2 IRQ handler and fixes

Original:

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSend(rx_queue, &byte, portMAX_DELAY);
        vTaskDelay(1);
    }
}
```

## Bug 1 — Blocking queue send inside an ISR

`xQueueSend(rx_queue, &byte, portMAX_DELAY)` is the task-side, *blocking* API.
Calling it from an interrupt handler is illegal in FreeRTOS: if the queue is
full it will try to block the "current task" — which is really whatever was
interrupted — causing corruption, missed deadlines, or a crash/hang.

**Fix:** use `xQueueSendFromISR(rx_queue, &byte, &woken)`, the interrupt-safe
variant that never blocks; it returns immediately whether or not it succeeded.

## Bug 2 — `vTaskDelay(1)` inside the ISR

`vTaskDelay` blocks the calling task and relies on being called from task
context. In an ISR it is meaningless (at best it corrupts the interrupted
task's delay list; at worst it hard-faults) and it wastes precious ISR time —
an ISR must be as short as possible. A receive ISR also has no reason to
delay: there is nothing to "give up" the CPU for.

**Fix:** removed entirely. The ISR simply processes the byte and returns.

## Bug 3 — No overflow / queue-full policy

The original doesn't handle the queue being full at all (it blocks instead).
A correct ISR needs a non-blocking policy.

**Fix:** if `xQueueSendFromISR` fails (queue full), the byte is dropped and the
handler returns promptly, guaranteeing a bounded ISR execution time even under
back-pressure.

## Bug 4 — Missing context switch from ISR

If posting the byte unblocks a higher-priority task, that task should run at
the next interrupt exit, not after some later tick. FreeRTOS FromISR APIs
report this via the `pxHigherPriorityTaskWoken` argument, and the port yields
via `portYIELD_FROM_ISR()` / `portEND_SWITCHING_ISR()`.

**Fix:** pass a `BaseType_t woken = pdFALSE` to `xQueueSendFromISR` and call
`portYIELD_FROM_ISR(woken)` at the end of the handler.

## Bug 5 — Receive error flags never handled (interrupt storm on overrun)

The handler only checks RXNE and never looks at the error bits (ORE/NE/FE/PE).
On this USART family an error flag is cleared only by the specific access
sequence **read SR, then read DR**.

The original *does* read DR — but only inside the `if (RXNE)` branch. So it is
fine while RXNE is set. The bug is the case where the ISR is entered with an
error flag set **and RXNE clear** (e.g. DR was already read elsewhere between
the flag being set and the ISR running). In that case the original never reads
DR, so the error flag is never cleared. With RXNEIE enabled the flag keeps the
interrupt line asserted and the ISR re-fires forever — an interrupt storm on a
stuck condition.

**Fix:** the corrected handler reads `SR` first, then acts on whichever relevant
bits are set:

- **RXNE set:** read DR to clear RXNE (and any error flag set with it). If
  NE/FE/PE are set the byte is corrupt on the wire, so it is **consumed but not
  posted** to the queue — the consumer only ever receives good bytes. ORE alone
  means an *earlier* byte was lost; the byte currently in DR is intact, so it
  **is** posted.
- **RXNE clear but an error flag set:** still perform the SR→DR read to clear
  the error flag, discarding the stale byte. This is what prevents the storm in
  the "error flag set, RXNE clear" case that the original misses.

Either way every path that can have an error flag set clears it, so no error
condition can leave the interrupt stuck.