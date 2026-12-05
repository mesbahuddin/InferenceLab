<thinking>
The user asks: what's wrong with this USART2 receive interrupt handler under FreeRTOS on Cortex-M4. Issues:

1. `xQueueSend` with `portMAX_DELAY` in an ISR — illegal. Must use `FromISR` variants and pass a `BaseType_t` higher-priority-was-switched-occurred-out variable, and use `xQueueSendFromISR` or `xQueueGenericSendFromISR`. Also `portMAX_DELAY` timeout is not meaningful in ISR — use 0.
2. `vTaskDelay(1)` in an ISR — illegal; it's a block/delay function, not ISR-safe, would corrupt scheduler / crash. Remove entirely.
3. Missing `yield` / `portYIELD_FROM_ISR` after queuing — needed to wake the higher priority task immediately.
4. RXNE handling: reading DR clears RXNE, that's fine. But should also handle other errors (ORE, FE, NE, PE) — overrun error: if ORE set, need to read SR then DR to clear; otherwise stuck. Also should consider DMA. Also not checking RXNEIE.
5. Queue declaration "already included" — but the queue must be created with size ≥ 2 (FreeRTOS requires xQueueLength >= 2 for FromISR usage). Mention that as a note, not code.
6. Also `uint8_t byte` — pass address fine.
7. Should be declared appropriately? ISR handler naming fine for Cortex-M (startup file expects USART2_IRQHandler).
8. Also the priority: the USART IRQ must be configured at or below configMAX_SYSCALL_INTERRUPT_PRIORITY (numerically >=), else FreeRTOS API calls from it are illegal. That's a configuration note.

Also potentially: SR register check should be masked properly, and reading DR when RXNE only. Also handling ORE means bytes lost.

Let me write the corrected handler.

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* Receive data register not empty: reading DR returns the byte and
       clears RXNE. */
    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)(USART2->DR & 0xFFU);

        /* ISR-safe queue API only, zero timeout, and tell the ISR
           whether a higher priority task must be woken. */
        (void)xQueueSendToBackFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        /* If the queue was full the byte is dropped deliberately – never
           block inside an ISR. */
    }

    /* Any error flag: DR has already been read above if RXNE was set, so
       we only need to clear the flags here by another SR read + DR read. */
    if (sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
        /* ORE cannot be cleared while RXNE=1; the read of DR above (when
           RXNE was set) also clears ORE. Read SR+DR once more to flush the
           remaining error condition. */
        (void)USART2->DR;   /* dummy read: clears error flags */
    }

    /* Request a context switch now, outside of the queue call. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Hmm, careful with the dummy read: if RXNE was set and error occurred (ORE), reading DR cleared both. If RXNE wasn't set but ORE set, then DR read is harmless (DR retains last value; reading it doesn't hurt). Actually reading DR when nothing pending is harmless. Fine.

Note: for STM32F1 (USART_SR names, USART2, Cortex-M3 for F1; F4 uses ISR register names). The code uses USART_SR_RXNE which is STM32F1 style. The question says Cortex-M4 so maybe STM32L4/G0 etc. Actually let's be generic but note that on F0/L4/G-series the register is ISR not SR, and RXNE bit is USART_ISR_RXNE. I'll mention it in prose. Better: use macros consistently with what they gave (USART2->SR, USART_SR_RXNE) but mention alternative.

Also mention: if queue length 1, must be >=2. And ISR priority. And `xQueueSendToBackFromISR` vs `xQueueSendFromISR` (macro). Also could avoid `portYIELD_FROM_ISR` needing `taskYIELD`? No, portYIELD_FROM_ISR(x) is correct.

Also note: don't call vTaskDelay; if you need periodic behaviour, use a timer/task.

Also note: `portMAX_DELAY` as timeout compiles but is meaningless/ignored; the FromISR functions ignore it, but conceptually wrong.

Also consider dropping `byte` copy: fine.

Let me also mention that FreeRTOS provides `xQueueGenericSendFromISR`. And that `xQueueSendFromISR` is the same.

Also, one more subtle issue: no `while` loop — if multiple bytes pending... RXNE only holds one byte, so single if is fine, but you could use a while loop. Actually with RXNE you can only read while RXNE=1; if more bytes arrive during ISR, another interrupt fires (if RXNEIE enabled and not masked). A `while ((sr = USART2->SR) & USART_SR_RXNE)` loop is arguably better for throughput. I'll use a loop to drain, with overflow handling. But careful: the loop with xQueueSendFromISR each iteration is fine. Let me use a do/while drain to handle back-to-back bytes, with a bounded count? Not necessary. I'll keep the simple `if` plus mention optionally a loop. Actually I'll implement a loop — it's more robust and avoids latency. Hmm, but each iteration calling xQueueSendFromISR from ISR is fine (it's just a list operation). Keep it simple: loop.

Let me write final answer: first list the bugs, then code block, then notes about prerequisites.

Structure:
- What's wrong (4 items: blocking xQueueSend in ISR, no FromISR variant + no woken flag, vTaskDelay in ISR, missing yield; plus error flags/ORE not handled, RXNE only single read; plus notes on queue length ≥2 and ISR priority ≤ configMAX_SYSCALL_INTERRUPT_PRIORITY).
- Corrected code.
- Notes.

Keep concise-ish but complete.
</thinking>

## What's wrong

1. **`xQueueSend()` in an ISR.** The plain `xQueueSend()` can block (it uses the block time to put the calling task on a waiting list and may call `vTaskSwitchContext()`/`taskYIELD` with an invalid "current task"). Only the `…FromISR()` variants may be called from an interrupt. `portMAX_DELAY` is meaningless there anyway — the ISR can't block, so the timeout must be `0`.

2. **No `pxHigherPriorityTaskWoken` argument.** The `FromISR` API needs a `BaseType_t *` so it can report that a task with higher priority than the interrupted one was unblocked. Without it you have no way to know a switch is due.

3. **`vTaskDelay(1)` in an ISR is illegal.** It tries to move the *interrupted* task (possibly the idle task, or nothing at all) to the blocked list, then calls the scheduler. It will corrupt the ready lists or hard-fault. All timing belongs in a task or a software timer.

4. **No `portYIELD_FROM_ISR()`.** Without it the woken task isn't started until the next tick/SysTick-triggered switch, adding up to a tick of latency.

5. **Error flags not handled.** `ORE/NE/FE/PE` are never cleared. In particular an `ORE` that isn't cleared (SR read + DR read) freezes reception permanently — RXNE stops updating and you silently lose the rest of the stream.

6. **Minor:** only one byte is drained per interrupt. Draining in a loop is fine and cheaper (one SR/DR access pair per byte). Also, only check `RXNE` if `RXNEIE` is enabled — otherwise you never get in here at all.

## Corrected handler

```c
/* rx_queue must be created with an length >= 2 for the FromISR API to be safe,
   and the USART2 interrupt must be set to a priority NUMERICALLY >= 
   configMAX_SYSCALL_INTERRUPT_PRIORITY (i.e. priority value equal or lower
   importance) so that FreeRTOS API calls from it are allowed. */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t   sr;

    /* Drain all pending bytes: reading DR clears RXNE. */
    while ((sr = USART2->SR) & (USART_SR_RXNE | USART_SR_ORE |
                                USART_SR_NE  | USART_SR_FE |
                                USART_SR_PE)) {

        if (sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
            /* Error frame / noise / overrun: the byte in DR is suspect.
               Just consume it to clear the flags (and ORE, which cannot be
               cleared while RXNE is still set), and drop it. */
            (void)USART2->DR;
            continue;
        }

        /* Normal byte: reading DR returns the data and clears RXNE. */
        {
            uint8_t byte = (uint8_t)(USART2->DR & 0xFFU);

            /* ISR-safe queue call, no blocking, report pending switch. */
            (void)xQueueSendToBackFromISR(rx_queue, &byte,
                                          &xHigherPriorityTaskWoken);
            /* If the queue is full the byte is intentionally discarded:
               an ISR must never block waiting for space. */
        }
    }

    /* Cause the context switch here, not inside the queue call. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Notes

* On STM32F0/L4/G0/H7 families the status register is named `ISR` (`USART2->ISR`, `USART_ISR_RXNE`, …) instead of `SR`; the logic is identical.
* If you were using `vTaskDelay(1)` to throttle or pace the stream, do that in the receiving task or with a FreeRTOS software timer — never in the ISR.
* For high baud rates, prefer DMA (`DMA` + circular buffer + `xSemaphoreGiveFromISR`/`xQueueSendFromISR` on the half/complete transfers) so the CPU isn't interrupted per byte.
* `xQueueSendFromISR()` and `xQueueSendToBackFromISR()` are equivalent; the latter is just more explicit. Use `xQueueReceive()` (not a `FromISR` variant) in the consumer task.