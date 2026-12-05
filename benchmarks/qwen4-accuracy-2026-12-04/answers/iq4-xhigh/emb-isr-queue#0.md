<thinking>
The user asks: what's wrong with this USART2 receive interrupt handler running under FreeRTOS on Cortex-M4, and give a corrected handler.

Problems:
1. Blocking call in ISR: `xQueueSend(rx_queue, &byte, portMAX_DELAY)` — must not block inside an interrupt. Should use `xQueueSendFromISR` (or `xQueueGiveFromISR`).
2. Missing ` BaseType_t xHigherPriorityTaskWoken = pdFALSE;` and `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` — no context switch triggered, so a higher priority task unblocked won't run until next interrupt/tick.
3. `vTaskDelay(1)` inside ISR — illegal; delays are for tasks, this would corrupt the kernel (it would modify the calling task's delay list, and in an ISR there's no task context; FreeRTOS's vTaskDelay would try to place the current TCB on a delay list — undefined behavior/crash). Remove entirely.
4. Missing check of error flags / ORE (overrun). If RXNE stays set and errors like ORE, FE, NE, PE occur — reading DR clears RXNE, but ORE needs clearing sequence (read SR then DR). Actually on STM32F1/F4, ORE is cleared by reading SR then DR. Best practice: check for errors and discard the byte, and if overrun occurs, we need to handle. Also if RXNE=1 and no error.
5. Not checking that the queue is not full — but with FromISR and portMAX_DELAY it would just drop the byte. Better to use a short/zero timeout and handle full case (drop byte or count errors). Since blocking is illegal, use 0 timeout and count dropped bytes.
6. The SR check: `USART2->SR & USART_SR_RXNE` — should also handle TXE/TC bits not causing issues; but this handler only handles RXNE which is fine. However, best practice is to write `if ((USART2->SR & USART_SR_RXNE) != 0)` — fine. Also the interrupt must be enabled in NVIC — but declaration assumed.
7. Reading DR unconditionally clears RXNE, fine. But should read SR only once (volatile read into local) to avoid re-reading and to have a consistent snapshot; SR read is needed for the read-then-DR sequence for ORE clearing.
8. `uint8_t byte` — fine; the queue item size must match. Fine.
9. `portMAX_DELAY` in ISR is a hard error in FreeRTOS (configASSERT blocks it).
10. Also should ensure the queue is created with mutex... no. Also, ISR priority must be at or below `configMAX_SYSCALL_INTERRUPT_PRIORITY` (i.e., numerically >= ). That's a configuration note worth mentioning.
11. Also note: missing volatile on shared count variable.
12. Also the handler should not be re-entered... fine.

Let me write the corrected handler.

```c
/* Statistics: can be inspected by another task via a second queue or atomically */
static volatile uint32_t ulRxOverflowCount = 0;  /* bytes lost because queue full */

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t ulSR = USART2->SR;         /* single snapshot of SR */
    uint16_t usDR;

    /* RXNE set: a byte has been received.
       Reading DR (below) clears RXNE and is also the second step of the
       ORE-clearing sequence (SR read then DR read). */

    if (ulSR & USART_SR_RXNE) {
        usDR = (uint16_t)USART2->DR;    /* always read DR: clears RXNE */

        /* Overrun / noise / framing / parity errors: discard the byte,
           do not push garbage into the queue. */
        if (ulSR & (USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) {
            ulRxOverflowCount++;        /* keep SR read before DR read => ORE cleared */
        } else {
            uint8_t ucByte = (uint8_t)usDR;
            if (xQueueSendFromISR(rx_queue, &ucByte, &xHigherPriorityTaskWoken) != pdTRUE) {
                ulRxOverflowCount++;    /* queue full -> drop byte, never block here */
            }
        }
    }

    /* Any other RXNE-related flags that are set and not handled here... */

    if (xHigherPriorityTaskWoken != pdFALSE) {
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

Note about ORE clearing: The reference manual: the ORE bit is cleared by the sequence: read SR then read DR. Actually STM32 says "ORE is cleared by a read to the USART_SR register followed by a read to the USART_DR register." So reading SR then DR clears it. Good — our code always reads DR when RXNE is set. But if ORE set without RXNE... ORE is only set when RXNE=1 basically (a new byte arrives while RXNE=1). So fine.

Hmm, but careful: some variants (STM32F4 UART with ORE) — same sequence. Fine.

Also mention: if the error occurred, we should still count. Also possibly we should handle the case that on F4 with 9-bit data etc.

Also should mention that we could add handling for TXE if interrupt is shared — but the handler is only RX. Might add a note that if the same IRQ is enabled for TX, handle TXE separately. I'll mention in text but keep handler RX-only, maybe with a defensive read of DR to avoid leaving unhandled flags? Actually if TXE or TC interrupt enabled and not cleared, interrupt storm. I'll note it.

Also worth noting: the queue item size must be >= sizeof(uint8_t) and queue created before use; queue handle must not be used before scheduler start etc.

Also mention NVIC priority requirement: configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY — the USART2 ISR priority must be numerically greater than or equal to (lower priority than) configMAX_SYSCALL_INTERRUPT_PRIORITY so FromISR APIs are safe. On STM32, must use priority grouping 4 (all preemption bits) so priorities are 0..15 for the kernel check.

Let me also mention "vTaskDelay(1) inside the ISR" is the worst offender — it will put the interrupted (random) task on a delay list, corrupting the ready lists / could hang the kernel; in FreeRTOS+ it may also trip configASSERT.

Also: `portMAX_DELAY` in ISR triggers configASSERT failure in FreeRTOS (vTaskSuspendAll-based). Yes.

Write the answer with a list of bugs then the code block.

I'll present the final code with the queue declaration reference and a full file-ish snippet perhaps. The user says "The FreeRTOS, register and queue declarations are already included." So just the handler. But maybe include the counter. I'll include the counter as static volatile.

Let me produce the answer.
</thinking>

## What is wrong

| # | Problem | Why it's a bug |
|---|---------|----------------|
| 1 | `xQueueSend(..., portMAX_DELAY)` in an ISR | This is the blocking, task-context version. It calls `taskENTER_CRITICAL`/list manipulation meant for tasks and, with `portMAX_DELAY`, will simply trip a `configASSERT` (or deadlock/corrupt the list pointers). The ISR variant is `xQueueSendFromISR()`, which never blocks and must be given a *pointer to a "woken" flag initialised to `pdFALSE`*. |
| 2 | `vTaskDelay(1)` inside the interrupt | Catastrophic. `vTaskDelay()` removes *the current TCB* from the ready list and puts it on a delay list — but the "current task" here is whatever was interrupted at random. This corrupts the ready/delayed lists and typically hangs or crashes the kernel. Delays belong in tasks, never in an ISR. |
| 3 | No `portYIELD_FROM_ISR()` | If sending to the queue unblocks a higher-priority task, the yield is lost: the task will not run until the next tick or the next interrupt. Latency becomes a full tick, or worse, unbounded. |
| 4 | Error flags ignored | `ORE`, `NE`, `FE`, `PE` are never checked, so noise/framing/overrun bytes are silently fed into the queue as valid data. On overrun the flag also stays set → the flag is never cleared → possible interrupt storm. |
| 5 | No "queue full" handling | With a real FromISR call and no timeout you must cope with a full queue (drop the byte and count it). Silently discarding, or blocking, are both wrong. |
| 6 | SR read more than once / non-deterministic snapshot | SR bits are cleared by reading. Read SR **once** into a local, then read DR exactly once. Note the ORE-clearing sequence is *read SR, then read DR* — reading DR unconditionally when RXNE is set satisfies it. |
| 7 | No volatile stat counter / no mention of IRQ priority | Any counter shared with a task must be `volatile`. Also the USART2 interrupt must be configured at a priority **numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`** (i.e. *lower* urgency), with a priority grouping that gives it a preemption level the kernel can compare — otherwise the `...FromISR` APIs are unsafe. |

## Corrected handler

```c
/* Bytes lost: queue was full, or a frame arrived with an error flag set.
  volatile because a task may read it (e.g. for a health/status message). */
static volatile uint32_t ulRxDroppedCount = 0;

void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;   /* MUST start at pdFALSE */
    uint32_t   ulSR  = USART2->SR;                  /* one snapshot of SR only */
    uint16_t   usDR;

    if ((ulSR & USART_SR_RXNE) != 0U)
    {
        /* Always read DR exactly once when RXNE is set:
           - this clears RXNE, and
           - the SR-read -> DR-read order clears ORE if it was set.           */
        usDR = (uint16_t)USART2->DR;

        /* Frame/parity/noise errors, and overrun: drop the byte, do not queue it. */
        if ((ulSR & (USART_SR_PE | USART_SR_FE | USART_SR_NE | USART_SR_ORE)) != 0U)
        {
            ulRxDroppedCount++;
        }
        else
        {
            uint8_t ucByte = (uint8_t)usDR;

            /* Non-blocking FromISR send: 0 ticks = "fail now if full".
               Never use portMAX_DELAY here.                                  */
            if (xQueueSendFromISR(rx_queue, &ucByte,
                                  &xHigherPriorityTaskWoken) != pdTRUE)
            {
                ulRxDroppedCount++;   /* queue full -> drop, never block     */
            }
        }
    }
    /* If TXE/TC interrupts are also enabled on USART2, handle their flags here
       too, otherwise the NVIC will re-enter this ISR forever. */

    if (xHigherPriorityTaskWoken != pdFALSE)
    {
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);  /* pending context switch */
    }
}
```

Notes on the surrounding setup (not part of the handler, but required for it to be correct):

* `rx_queue` must be created **before** the ISR can fire, with `uxQueueMessagesWaiting()` sized for `sizeof(uint8_t)` items, and deep enough to absorb bursts (a tick-based task consuming one byte per wake-up will overrun a short queue at 115200 baud ≈ 11.5 kB/s).
* Set the USART2 NVIC priority to something like `configMAX_SYSCALL_INTERRUPT_PRIORITY` or numerically higher (less urgent), and use `HAL_NVIC_SetPriority`/`NVIC_SetPriority` with a 4-bit preemption grouping.
* Prefer draining multiple bytes per interrupt (or using DMA + a half/complete interrupt) if the throughput is high; the per-byte interrupt cost dominates above a few tens of kbaud.