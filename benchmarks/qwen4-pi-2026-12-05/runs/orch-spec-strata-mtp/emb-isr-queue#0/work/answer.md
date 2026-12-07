# Bugs in the original USART2 ISR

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

## Bug 1 — `xQueueSend()` called from an interrupt

`xQueueSend()` is the task-level queue API. It can block and it does not
tell the scheduler which task (if any) was unblocked, so no context switch
would occur — and worse, if the queue were ever to block inside an ISR the
system would deadlock or corrupt state.

**Fix:** use `xQueueSendFromISR(rx_queue, &byte, &woken)`, the ISR-safe
variant. It never blocks and reports via `woken` whether a task of priority
>= the ISR's was unblocked.

## Bug 2 — `portMAX_DELAY` as the wait time

Waiting forever is meaningless (and illegal) in an ISR: an interrupt handler
must never block. Note that `xQueueSendFromISR` (see `include/board.h`)
has no wait-time parameter at all — it never blocks by design — but passing
`portMAX_DELAY` to a blocking API signals the fundamental mistake.

**Fix:** the ISR never waits. When the queue is full, `xQueueSendFromISR`
returns `errQUEUE_FULL`; the corrected handler simply **drops the incoming
byte**. This is the standard policy for a full RX queue in a receive ISR:
the ISR must keep running so it can clear the peripheral and service further
interrupts; the byte is lost rather than stalling the whole system.

## Bug 3 — `vTaskDelay(1)` inside the ISR

`vTaskDelay()` puts the *calling* task to sleep. Called from ISR context it
would block/delay the interrupt handler itself (or crash), and a delay in an
ISR is never acceptable. It also pointlessly throttles reception.

**Fix:** removed entirely. No delays of any kind belong in an ISR.

## Bug 4 — No deferred context switch requested

Even with the FromISR API, the higher-priority task that was unblocked by
the queue send will not run until the next tick or syscall unless the ISR
explicitly requests a yield.

**Fix:** the handler captures the `woken` flag from `xQueueSendFromISR()`
and calls `portYIELD_FROM_ISR(woken)` at the end, so a switch happens
immediately when (and only when) a higher-priority task was made ready.

## Bug 5 — Receive error flags (ORE, etc.) are not handled

On an STM32F4-style USART, an overrun (ORE) sets the error flag; if
RXNEIE is enabled the RXNE interrupt keeps firing, and the flags are only
cleared by the hardware sequence **read SR, then read DR**. The original
handler only ever reads DR when RXNE is set, and ignores the error flags
entirely. If ORE is set while RXNE is not (or an error arrives between
bytes), the error condition can leave the interrupt stuck re-firing forever,
locking up the system.

**Fix:**
- The handler caches SR once, then:
  - If RXNE is set: read DR (which also completes the clear sequence). If
    PE/FE/NE are also set, the byte itself is corrupted and is dropped
    instead of queued; the DR read has already cleared the flags. ORE is
    deliberately *not* treated this way: on the STM32F4, ORE means a
    *subsequent* byte was lost because DR wasn't read in time — the byte
    currently in DR is the last good byte and is still queued as normal
    (the overrun is thereby noted, and the valid data is not discarded).
  - Else if an error/idle flag is set (e.g. a stale overrun with no data):
    do a dummy read of DR after the SR read, performing the required
    "SR then DR" clearing sequence so the flags are cleared and the
    interrupt cannot re-fire.

## Notes

- **NVIC priority precondition:** for any `...FromISR` API call to be legal,
  the USART2 interrupt's NVIC priority must be numerically at or above
  (i.e. logically lower or equal urgency than)
  `configMAX_SYSCALL_INTERRUPT_PRIORITY`
  (`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`). Interrupts configured
  with a higher urgency (numerically lower priority value) than that
  threshold must not call FreeRTOS FromISR APIs. The interrupt priority
  itself is set up elsewhere; the ISR just relies on this precondition.
- `rx_queue` is declared `extern` in `board.h`, so the handler does not
  define it.
- `configASSERT` is available from `board.h` if defensive checks are desired;
  the handler above keeps the ISR minimal and lock-free by design.