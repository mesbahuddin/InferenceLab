<thinking>
The user wants me to identify what's wrong with this USART2 interrupt handler and provide corrected code.

Issues:
1. `vTaskDelay(1)` inside an ISR — illegal in FreeRTOS; delays the scheduler tick / crashes. Must be removed.
2. `xQueueSend` with `portMAX_DELAY` in ISR — must use `FromISR` variant. `xQueueSend` from ISR will corrupt/panic (it will try to block, assert, or corrupt the queue). Use `xQueueSendFromISR` (or `xQueueOverwriteFromISR` for a single-slot queue).
3. Need to pass a `BaseType_t` pxHigherPriorityTaskWoken and call `portYIELD_FROM_ISR()` / `portEND_SWITCHING_ISR()` to ensure the woken task runs immediately.
4. Reading DR clears RXNE — reading SR then DR is the correct clear sequence. But there's a subtlety: reading SR and then DR is fine. However, better practice is to check RXNE and also handle other flags/overrun errors. Actually, the main point: on STM32, the RXNE flag is cleared by reading DR. But if we only clear when RXNE, we might leave other interrupts enabled — e.g., if IDLE, ORE, PE, FE, or TXE interrupts are enabled in the CR1 register, the interrupt handler will re-enter forever (interrupt storm) because the flag isn't cleared. Should handle those.
5. Also, the ISR should be declared with `void` return (it is), and FreeRTOS ISR safety: the handler should be re-entrant safe, which it is.
6. Also there's the possibility that the queue could be created with mutex... no.

Also mention: the overrun error ORE — if ORE is set, reading DR may not clear it; must read SR then DR to clear. Actually for STM32F1/F4, ORE is cleared by the same SR read + DR read sequence.

Also note: `portMAX_DELAY` in `xQueueSendFromISR` is allowed (it just won't block). But better to use 0 or a short timeout so the ISR never blocks — actually FromISR variants never block regardless. It's fine.

Let me write a corrected handler:

```c
void USART2_IRQHandler(void)
{
    uint32_t sr = USART2->SR;
    uint32_t cr1 = USART2->CR1;

    /* Handle RXNE: read DR to clear the flag */
    if ((sr & USART_SR_RXNE) && (cr1 & USART_CR1_RXNEIE)) {
        uint8_t byte = (uint8_t)USART2->DR;
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }

    /* Handle IDLE line detection (end of a reception frame) */
    if ((sr & USART_SR_IDLE) && (cr1 & USART_CR1_IDLEIE)) {
        (void)USART2->DR; /* read SR+DR to clear IDLE */
    }

    /* Handle framing / noise / overrun errors */
    if (sr & (USART_SR_FE | USART_SR_NE | USART_SR_OR)) {
        (void)USART2->DR; /* clear error flags by SR read + DR read */
    }
}
```

Hmm, but should I include the extra flags? The question says "give a corrected handler." The core fixes: FromISR variant, remove vTaskDelay, yield. I'll include the defensive handling but keep it clean. Maybe mention that if only RXNEIE is enabled, the extra blocks are harmless but guard against interrupt storms.

Actually, let me think about whether to include the ORE handling. If RXNE interrupt is enabled and ORE occurs... Actually on STM32, when ORE is set and RXNE... The RM says: "Once the RDR content is read, the RXNE flag... An overrun error (ORE) is set when..." Hmm. In STM32F1/F4, if RXNEIE is set and ORE is set, does the interrupt fire? The ORE flag doesn't itself generate an interrupt unless errors interrupt is enabled (ERRIE with EIE). Actually there's a subtlety: on some STM32 families, when ORE is set, RXNE remains... no. Let's not over-engineer. I'll include a brief note.

Let me be careful: reading DR when RXNE is not set would read garbage. In the error-handling block, reading SR then DR is the standard sequence to clear ORE/LIN etc. But if we only enter that branch when an error flag is set, reading DR is the correct clear sequence. Good.

Actually there's a risk: if RXNE and ORE both set, we read DR once in the first branch, clearing both RXNE and ORE (since the SR read + DR read sequence clears ORE). Then the second condition would still be true based on the cached `sr`, and we'd read DR again with no data — reading a stale/garbage byte from DR. Hmm, that could inject a garbage byte? No — in that branch we don't push to the queue, we just discard. So no garbage is enqueued. But it does a spurious DR read. That's fine, but let me restructure to avoid it: use if/else-if chain or handle it in one block.

Better structure:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)(USART2->DR & 0xFFU);  /* reading DR clears RXNE (and ORE after SR read) */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    if (sr & (USART_SR_IDLE | USART_SR_ORE | USART_SR_FE | USART_SR_NE)) {
        (void)USART2->DR;  /* SR+DR read sequence clears these */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Hmm, but the IDLE case: if IDLE is set and RXNE is set, both handled. If IDLE set but RXNE clear (idle with no data), we just read DR to clear. Fine.

But careful: if we read DR when RXNE is clear (only IDLE set, no data), we'd read a stale value — but we discard it, so fine. Actually reading DR when RXNE=0... the reference manual says reading DR returns the RDR content; it's a read-only register so no harm.

Hmm, one concern: some might argue that in the error-only case, you shouldn't read DR. But the standard ST clear sequence is: read SR then read DR. OK.

Let me simplify and focus. I'll present:

Main problems:
1. `vTaskDelay(1)` in an ISR — illegal, blocks/crashes the scheduler (and FreeRTOS's ISR-safe config asserts). Also it makes the ISR wait a full tick while holding the UART — guaranteed data loss.
2. `xQueueSend()` with `portMAX_DELAY` in ISR — wrong API; the non-FromISR version may block and uses critical sections not allowed in ISR context. Use `xQueueSendFromISR()`.
3. No `pxHigherPriorityTaskWoken` / `portYIELD_FROM_ISR()` — the woken task may not run until the next tick or on ISR exit, adding latency (or with some ports, not yielding at all).
4. Missing handling of other USART flags / overrun — if IDLEIE/ERRIE/TXE/TC enabled, the ISR can storm because flags aren't cleared. Also ORE not cleared → receiver stuck.
5. Possibly: not masking/limiting — minor.
6. Also note `rx_queue` must be created before scheduler start and the handler is fine being called; also note if queue uses mutex... skip.

Also: should not use portMAX_DELAY semantics issue — FromISR never blocks so it's fine, but I'll use 0 for clarity? Actually with `xQueueSendFromISR`, the xTicksToWait param is ignored (must be 0 typically). I'll pass 0.

Let me also mention that the ISR should ideally be short and not do much work; the byte-level queueing is right.

I'll give the final code block with a concise explanation. Also maybe provide an optional variant using `xQueueOverwriteFromISR` if it's a 1-deep queue. Keep it focused.

Let me write the answer.

Also worth noting: FreeRTOS Cortex-M4 port — `portYIELD_FROM_ISR` is defined; in older versions `portEND_SWITCHING_ISR`. Mention.

One more thing: the SR read must happen before the DR read — that's satisfied.

Also, declare handler with `void USART2_IRQHandler(void)` — matches vector table. Good.

I'll write the final answer.
</thinking>

## What's wrong

| # | Problem | Why it's a bug |
|---|---------|----------------|
| 1 | `vTaskDelay(1)` inside the ISR | Delays are a **task‑context only** API. Calling it from an ISR corrupts the ready lists / trips `configASSERT()`. Even if it "worked", it would stall the handler for a whole tick while the UART keeps shifting in bytes → guaranteed overrun and data loss. |
| 2 | `xQueueSend(...)` instead of `xQueueSendFromISR(...)` | The plain queue APIs use the *task* critical‑section macros and may try to block. From an ISR you must use the `...FromISR` variants, which are ISR‑safe and never block. |
| 3 | `portMAX_DELAY` as the block time | Meaningless/dangerous in an ISR. Use `0` — the `FromISR` variants ignore the timeout anyway. |
| 4 | No `pxHigherPriorityTaskWoken` + `portYIELD_FROM_ISR()` | If the RX task has higher priority than whatever was interrupted, the context switch is not requested, so the task may not run until the next SysTick (extra latency, more overrun risk). |
| 5 | Only `RXNE` is serviced | If `IDLEIE`, `ERRIE/EIE`, `TXEIE` or `TCIE` are enabled in `CR1`, those flags are never cleared → the NVIC sees a pending flag forever → **interrupt storm**. An `ORE` (overrun) also has to be cleared, otherwise the receiver locks up. |
| 6 | Minor | Reading `SR` *before* `DR` is correct (that's the flag‑clear sequence) — keep that order; it also clears `ORE`. |

## Corrected handler

```c
/* USART2 receive interrupt handler (FreeRTOS / Cortex-M4) */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;          /* must be read BEFORE DR */

    /* ---- Received byte ready: read DR to clear RXNE ---- */
    if ((sr & USART_SR_RXNE) != 0U) {
        uint8_t byte = (uint8_t)(USART2->DR & 0xFFU);   /* reading DR clears RXNE */

        /* ISR-safe queue post: never blocks, timeout ignored */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        /* queue full => byte dropped: that is the correct ISR behaviour */
    }

    /* ---- Clear the other flags so the IRQ cannot storm ---- */
    if ((sr & (USART_SR_IDLE | USART_SR_ORE |
               USART_SR_FE  | USART_SR_NE)) != 0U) {
        (void)USART2->DR;      /* SR read + DR read = official clear sequence */
    }

    /* (If TXE/TC interrupts are enabled in CR1, service them here too,
       e.g.  if (sr & USART_SR_TXE) transmit next byte from the TX buffer; )*/

    /* ---- Request an immediate context switch if needed ---- */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    /* older FreeRTOS ports: portEND_SWITCHING_ISR(xHigherPriorityTaskWoken); */
}
```

## Notes on the surrounding setup

* `rx_queue` must be created **before** `vTaskStartScheduler()` and must be large enough for the worst‑case burst (or use a DMA/circular buffer); if it overflows the ISR silently drops the byte, which is the only safe choice.
* The task side uses the ordinary blocking API, e.g. `xQueueReceive(rx_queue, &byte, portMAX_DELAY);`.
* The handler stays tiny and non‑blocking: parsing/protocol work belongs in the RX task, not in the ISR.
* `portYIELD_FROM_ISR()` is a macro that compiles to nothing unless a higher‑priority task was woken, so calling it unconditionally is correct and costs nothing.