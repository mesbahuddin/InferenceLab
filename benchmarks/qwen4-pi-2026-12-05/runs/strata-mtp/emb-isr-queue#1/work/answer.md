# What is wrong with the handler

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

1. **`xQueueSend()` is called from an interrupt.** FreeRTOS task API calls that can
   block are not ISR-safe: they are not re-entrant, they touch the *currently running
   task's* state, and `xQueueSend()` will hit `configASSERT(xQueue != NULL)` / assert or
   misbehave when the caller is an ISR. The ISR variants (`xQueueSendFromISR()` and
   friends) exist for exactly this.

2. **`portMAX_DELAY` as the wait time.** An ISR must never block. If the queue were
   ever full, the CPU would sit inside the interrupt forever, the tick interrupt would
   never run, and the whole system would deadlock (with every other ISR starved because
   they share the priority of this one). The ISR send must use `0` / "no wait".

3. **`vTaskDelay(1)` in an ISR.** Delaying is meaningless in an interrupt (there is no
   task to delay), and it corrupts the scheduler's ready lists / the calling task's
   delay list, and burns a full tick of ISR time per received byte — which at 115200 baud
   (~87 µs per byte, ~11.5 kB/s) would throttle reception to a crawl.

4. **No context switch request.** If the queue was empty and a higher-priority task was
   unblocked by the send, that task cannot run until the next tick interrupt. The handler
   must capture `xHigherPriorityTaskWoken` and call `portYIELD_FROM_ISR()` so the switch
   happens before returning.

5. **Error flags are ignored, and an overrun creates an interrupt storm.** Only `RXNE`
   is tested. With `ORE` set (receiver overrun — the classic symptom of a consumer that is
   too slow, exactly what this handler causes), `RXNE` stays set and stays pending, so the
   ISR re-enters endlessly. The handler must also look at `ORE | NE | FE | PE` (and
   optionally `IDLE`) and discard the untrustworthy byte. Reading `SR` followed by `DR`
   clears `RXNE` and the error flags, which is the documented escape sequence.

6. **Queue-full / dropped data is silently lost.** The result of the send is not checked,
   so overflow is invisible to the application. A drop counter (or a low-water-mark event)
   makes the problem diagnosable.

Minor point: `SR`/`DR` are read correctly (the `DR` read is what clears `RXNE`), but the
`volatile` register reads should be captured into locals once so the handler's view of
`SR` is consistent, and the `if (SR & RXNE)` test is better written against the exact set
of enabled/interrupting bits.

## Corrected handler

See `answer.c` (compiles clean with `-Wall -Wextra` for `-mcpu=cortex-m4 -mthumb`):
it uses `xQueueSendFromISR()` with no wait, requests a yield with
`portYIELD_FROM_ISR()`, drains `DR` once per entry so `RXNE` and `ORE` are cleared,
discards bytes received with `ORE/NE/FE/PE`, and counts dropped bytes.