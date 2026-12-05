<thinking>
We need to identify bugs:

1. Using portMAX_DELAY (blocking) in an ISR — must use ISR-safe API with 0 timeout (FromISR).
2. xQueueSend instead of xQueueSendFromISR.
3. vTaskDelay in ISR — illegal.
4. Missing yield check / portYIELD_FROM_ISR.
5. Missing clearing of other error flags (ORE, FE, NE) — reading DR clears RXNE but if ORE set, further issues. Also need to handle error flags to avoid interrupt storm.
6. Also RXNEIE not enabled maybe—out of scope.
7. Also should loop with `while` to drain, and clear RXNE.

Give corrected handler.

Let me write code:

```c
void USART2_IRQHandler(void)
{
    /* Read SR then DR: this ordering is what clears RXNE. */
    uint32_t sr = USART2->SR;

    if (sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_PE | USART_SR_FE | USART_SR_NE)) {

        /* Any error flag set together with RXNE means the byte in DR is
           unreliable, and ORE would re-trigger the interrupt forever. */
        if (sr & (USART_SR_ORE | USART_SR_PE | USART_SR_FE | USART_SR_NE)) {
            (void)USART2->DR;          /* discard, also clears flags */
            BaseType_t woken = pdFALSE;
            ... 
        }
```

Simpler: loop while RXNE:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint8_t byte;

    /* Drain the data register; reading SR then DR clears RXNE. */
    while (USART2->SR & (USART_SR_RXNE | USART_SR_ORE | USART_SR_PE | USART_SR_FE | USART_SR_NE))
    {
        uint32_t sr = USART2->SR;
        byte = (uint8_t)USART2->DR;   /* single read clears RXNE and ORE */

        if (sr & USART_SR_RXNE)
        {
            if (sr & (USART_SR_ORE | USART_SR_PE | USART_SR_FE | USART_SR_NE))
            {
                continue; /* byte lost/corrupt – drop it */
            }

            if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdTRUE)
            {
                /* Queue full: drop byte (or count overruns) rather than block. */
            }
        }
    }

    portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);
}
```

Note portEND_SWITCHING_ISR on Cortex-M4 is defined in portmacro.h for recent FreeRTOS (v10 includes portend_switching_isr?). Actually `portYIELD_FROM_ISR` is standard; `portEND_SWITCHING_ISR` is in FreeRTOS V10.3+? It's defined in some ports. Safest use portYIELD_FROM_ISR.

Explain problems and give code. Also note the ISR should be short — the processing moved to a task; queue depth should be sized. Also mention that queue must be created with enough length, and if using interrupt priority, configMAX_API_CALL_INTERRUPT_PRIORITY.

Also mention that on Cortex-M4 with NVIC priority, the ISR priority must be numerically >= configMAX_API_CALL_INTERRUPT_PRIORITY (i.e., numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY) for FromISR calls to be safe.

Write the answer.
</thinking>

## What's wrong

| # | Bug | Why it matters |
|---|-----|----------------|
| 1 | `xQueueSend(..., portMAX_DELAY)` in an ISR | The "FromISR" variants are the only legal ones in an interrupt. `xQueueSend()` may try to block, and blocking inside an ISR is undefined behaviour — the scheduler ends up context‑switching out of interrupt context. |
| 2 | `portMAX_DELAY` as the block time | Even the FromISR form must be called with `0` ticks; there is no such thing as waiting in an ISR. |
| 3 | `vTaskDelay(1)` in the ISR | Delaying a task requires a context switch and a tick‑driven delay list. Calling it from an ISR corrupts the scheduler state / crashes. It also stalls the whole CPU for a tick while UART data is arriving. |
| 4 | No `portYIELD_FROM_ISR()` | If the send unblocked a higher‑priority task, the ISR must request the pending yield, otherwise the response is delayed until the next tick. |
| 5 | Only `RXNE` is tested, error flags ignored | `ORE`, `FE`, `NE`, `PE` are cleared by the same *SR read → DR read* sequence. If `ORE` is left set (or the receiver is framing‑error spamming), the interrupt re‑fires immediately forever — an interrupt storm that locks up the system. |
| 6 | Single `if` instead of a drain loop | One byte per interrupt at high baud rates costs far more CPU than a loop that empties `DR`. |

The correct pattern: read the byte, push it with `xQueueSendFromISR()` and a zero timeout, discard it if the queue is full (the producer is too slow — never block), do the real work in a task.

## Corrected handler

```c
void USART2_IRQHandler(void)
{
    uint32_t sr;
    uint8_t  byte;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* Drain the data register: each SR read followed by DR read clears RXNE
       and ORE, so the loop terminates when no more data / errors are pending. */
    while ((sr = USART2->SR) & (USART_SR_RXNE | USART_SR_ORE |
                                USART_SR_FE  | USART_SR_NE  | USART_SR_PE))
    {
        /* The same read of DR clears the flags and returns the received byte. */
        byte = (uint8_t)USART2->DR;

        if (sr & USART_SR_RXNE)
        {
            /* Byte arrived but with a framing / parity / noise / overrun error:
               it is not trustworthy, drop it and keep the flags clear. */
            if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
            {
                continue;
            }

            /* ISR-safe call, zero block time, never blocks the interrupt. */
            if (xQueueSendFromISR(rx_queue, &byte,
                                  &xHigherPriorityTaskWoken) != pdTRUE)
            {
                /* Queue full -> consumer is too slow. Drop the byte instead of
                   stalling the ISR. Optionally count the loss for diagnostics. */
            }
        }
        /* else: error flag with no data (e.g. ORE set, DR already drained) —
           the DR read above has cleared it, just continue. */
    }

    /* Request a context switch only if a task with higher priority was made
       ready by the queue send. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Things to check outside the handler

* `USART2->CR1` must have `USART_IT_RXNEIE` (and `USART_UARTEN`) set, and the NVIC must enable `USART2_IRQn`.
* The NVIC priority of `USART2_IRQn` must be **numerically greater than or equal to** `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. at or below the FreeRTOS maximum API interrupt priority) — otherwise the `...FromISR()` calls are illegal.
* Size `rx_queue` for the worst-case burst (e.g. 128–256 entries at high baud) and have a task blocked on `xQueueReceive()` do the actual processing — that is what the stray `vTaskDelay(1)` was presumably trying to represent.