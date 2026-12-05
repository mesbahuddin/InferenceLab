<thinking>
The user wants a corrected ISR. Problems:

1. `vTaskDelay(1)` in an ISR — illegal, blocks; also ISRs must not call blocking functions. Should use `xQueueSendFromISR`.
2. `xQueueSend` with `portMAX_DELAY` in ISR — deadlock/illegal, must use `xQueueSendFromISR` with a `BaseType_t xHigherPriorityTaskWoken` and `portYIELD_FROM_ISR()`/`portEND_SWITCHING_ISR`.
3. Missing handling of other flags: ORE (overrun error) — must be read/cleared; DR read clears RXNE. Should not read DR when RXNE is 0 (reading DR when not needed can cause issues). Also need to handle framing/noise errors.
4. Missing clearing of interrupt source / possible need to disable interrupt on error.
5. Should not enable interrupt-driven while FIFO issues — but STM32F1 USART2 (this looks like F1 given `USART_SR_RXNE`) has no FIFO.

Let me write the corrected handler.

Key: read SR once into a local variable, then handle. Actually for STM32, reading DR clears RXNE; ORE is cleared by reading SR then DR (F1) or SR then DR sequence. The standard: read SR, then read DR.

Corrected:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* Any of these conditions means there may be a byte in DR */
    if ((sr & USART_SR_RXNE) != 0u) {
        uint8_t byte = (uint8_t)(USART2->DR & 0xFFu);  /* Reading DR clears RXNE */

        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* Queue full – drop the byte, do not block in the ISR */
        }
    }

    /* Overrun: the received byte was lost; SR must be read (done above)
       and DR read to clear the flag. */
    if ((sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) != 0u) {
        /* Read DR (if RXNE) already done above; a second dummy read
           is required when RXNE was not set. */
        if ((sr & USART_SR_RXNE) == 0u) {
            (void)USART2->DR;
        }
        /* Optionally count the error */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Hmm — careful: On STM32F1, ORE is cleared by reading SR then reading DR. Actually the ORE bit is cleared by software sequence: read SR then read DR. Note: reading DR when RXNE=0 — on F1 that's... Reading DR gives the pending data. Actually on F1, when ORE is set, the DR content is still valid (the last received byte) but a new byte is lost. Reading DR after SR read clears ORE. So the dummy read is fine and standard practice.

But there's a subtlety: reading DR clears RXNE too. So better to structure: if RXNE set, read DR (clears RXNE and ORE if ORE set). If ORE set but RXNE clear, read DR to clear ORE.

Let me restructure more cleanly:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    if (sr & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)(USART2->DR & 0xFFU); /* read clears RXNE (and ORE if set) */
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    } else if (sr & (USART_SR_ORE | USART_SR_IDLE)) {
        (void)USART2->DR;  /* dummy read: SR then DR clears ORE */
    }
    ...
}
```

Hmm, IDLE handling: IDLE flag cleared by SR read then DR read. But if IDLE and RXNE... Actually let's keep it simple and just handle ORE. But note ORE can also be set with RXNE. Let me handle:

Actually cleanest: 

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    const uint32_t sr = USART2->SR;
    uint8_t byte;

    /* RXNE: a byte is available.  Reading DR clears RXNE (and ORE when set). */
    if (sr & USART_SR_RXNE) {
        byte = (uint8_t)(USART2->DR & 0xFFU);
        (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    /* Error flags: clear the SR->DR sequence.  Only read DR again if no
       byte was fetched above, otherwise we would throw away good data. */
    if ((sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) != 0U &&
        (sr & USART_SR_RXNE) == 0U) {
        (void)USART2->DR;
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Also note: the ISR should probably check that the interrupt is enabled / handle spurious. And the interrupt should be enabled with `USART_IT_RXNE` (and possibly IDLE). Also should mention priority: ISR must run at a priority that is allowed to call FreeRTOS API (configMAX_SYSCALL_INTERRUPT_PRIORITY / configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY) — i.e., numerically >= that value. That's a setup note, not code.

Also mention that `vTaskDelay` in an ISR is undefined/illegal.

Also `portMAX_DELAY` never valid in ISR — must pass 0 (the FromISR variant ignores timeout anyway).

I'll also add an optional error counter and mention that dropping bytes when queue is full is better than blocking.

Let me also mention: if you want zero-loss, consider DMA or a bigger queue.

I'll give explanation of what's wrong, then the code block, then notes.

Let me write the answer with a short list of bugs then the corrected code.

Also careful about register names: `USART_SR_RXNE`, `USART_SR_ORE`, `USART_SR_NE`, `USART_SR_FE`, `USART_SR_PE`, `USART_SR_IDLE` — these are STM32F1 style (CMSIS stm32f1xx). For F0/L0/G0 etc. the names are `USART_ISR_RXNE` / `USART_ICR_OREC`. I'll note that. I'll use the names as in the given code plus ORE/NE/FE/PE.

Also, on newer STM32 (F2+ and later), you need to clear flags via ICR, and the SR->DR sequence still applies for ORE. I'll add a brief note.

Write final answer.
</thinking>

## What's wrong

| # | Problem | Why it's a bug |
|---|---------|----------------|
| 1 | `vTaskDelay(1)` inside an ISR | `vTaskDelay()` blocks and manipulates the scheduler's delayed list. Calling it from interrupt context corrupts the scheduler / triggers an assert. There is no such thing as "delay in an ISR". |
| 2 | `xQueueSend()` instead of `xQueueSendFromISR()` | The non‑ISR variant contains kernel integrity checks and can take the wrong path when called from an ISR. You must use the `...FromISR()` API. |
| 3 | `portMAX_DELAY` as the timeout | ISRs can never block. If the queue is full, a `portMAX_DELAY` send from an ISR is an immediate deadlock. The FromISR variant has no timeout — it just returns `pdFAIL` if the queue is full. |
| 4 | No `pdFALSE` woken‑flag / no `portYIELD_FROM_ISR()` | If sending the byte unblocks a higher‑priority task, the context switch is never requested, so the task doesn't run until the next tick (or, with `configMAX_SYSCALL_INTERRUPT_PRIORITY` misconfigured, not at all). |
| 5 | Overrun / framing / noise / parity errors ignored | `ORE` is never cleared. Once an overrun occurs on STM32F1 the receiver can stall, and you silently lose data with no diagnostic. `ORE` is cleared by a **read SR, then read DR** sequence. |
| 6 | Reading `DR` unconditionally would be wrong | `DR` must only be read when `RXNE` is set (or when deliberately clearing `ORE`), otherwise you steal the next received byte. |

Also check outside the handler: the USART interrupt must be enabled (`USART_IT_RXNE`, usually plus `USART_IT_IDLE`) and the **NVIC priority must be numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**, otherwise `xQueueSendFromISR()` is illegal.

## Corrected handler

```c
/* rx_queue must be big enough for your worst-case burst, e.g.
 * xQueueCreate(256, sizeof(uint8_t));
 */

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    const uint32_t sr = USART2->SR;   /* single read: cleared together with DR later */
    uint8_t  byte;

    /* ---- normal reception: DR read clears RXNE (and ORE when it was set) ---- */
    if ((sr & USART_SR_RXNE) != 0U)
    {
        byte = (uint8_t)(USART2->DR & 0xFFU);

        /* Never block in an ISR: drop the byte if the queue is full.
           (Better: size the queue so this cannot happen, or use DMA/circular buffer.) */
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS)
        {
            /* optional: xOverflowCount++ for diagnostics */
        }
    }
    /* ---- error conditions: SR-then-DR sequence clears ORE/NE/FE/PE ---- */
    else if ((sr & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) != 0U)
    {
        (void)USART2->DR;             /* dummy read, resynchronises the receiver */
        /* optional: xErrorCount++ ; resync logic here */
    }

    /* Ask the scheduler to switch now if a higher-priority task was unblocked */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Notes:

* `portYIELD_FROM_ISR()` is the modern name for `portEND_SWITCHING_ISR()`; both are fine.
* On STM32F0/F4/F7/H7/G0/L4 the flag macros are `USART_ISR_*` and some flags must be cleared via `USART_ICR`; the "read SR then read DR" rule for `ORE`/`RXNE` still applies.
* The "receive a byte, then wait a tick" pattern is the real design bug: nothing in an ISR should wait. If you need to rate‑limit the producer, use a timer task or let the consumer task decide, not `vTaskDelay()` here.
* For high baud rates prefer DMA into a circular buffer with the half/complete callbacks posting to the queue — that removes per‑byte interrupt overhead entirely.