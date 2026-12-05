<thinking>
The user wants me to find what is wrong with this USART2 ISR under FreeRTOS on Cortex-M4, and give a corrected handler.

Problems:
1. `xQueueSend` with `portMAX_DELAY` — blocks forever inside an ISR. ISRs must never block. Should use `xQueueSendFromISR` and pass a context-switch (`pxHigherPriorityTaskWoken`) pointer.
2. `vTaskDelay(1)` in an ISR — illegal; delays are not allowed in ISRs. Also pointless.
3. No port yield / context switch requested — `portYIELD_FROM_ISR()` needed (on Cortex-M with portMAX... actually with `configMAX_SYSCALL_INTERRUPT_PRIORITY`).
4. Missing interrupt priority constraint: ISR must run at or below (numerically >=) `configMAX_SYSCALL_INTERRUPT_PRIORITY` — FreeRTOS API from ISR only allowed at that priority. Worth mentioning but can't fix in code.
5. Missing other error/interrupt flags handling: reading DR clears RXNE; but ORE (overrun) error — if ORE set, RXNE stays and further handling; need to clear by reading SR then DR. Also could handle IDLE, FE, NE. Should handle and drain.
6. `uint8_t byte` — fine, but queue item size should be sizeof(uint8_t).
7. No ` BaseType_t xHigherPriorityTaskWoken = pdFALSE;` declaration.
8. Should return void; fine.
9. Also, the ISR doesn't check whether the queue was created / not used in interrupt... minor.
10. `USART2->SR & USART_SR_RXNE` — reading SR is fine, but reading DR is what clears RXNE. If ORE is set with RXNE, need care. Actually on STM32, when ORE=1, the RXNE bit still gets set and reading DR clears both. To handle overrun, read SR (already done) then read DR.

Let me write the corrected handler.

```c
/* Queue item size must be sizeof(uint8_t) and the queue must be created
   before this interrupt is enabled.  The USART2 interrupt must be enabled
   at a priority numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY
   (i.e. logically at or below the FreeRTOS maximum syscall priority). */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    /* RXNE not set, or a framing/noise/overrun error: still read DR to clear */
    if ((sr & (USART_SR_RXNE | USART_SR_ORE | USART_SR_NE | USART_SR_FE | USART_SR_PE)) != 0U) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE/ORE */

        if ((sr & USART_SR_ORE) == 0U) {      /* discard byte on overrun */
            (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        }
    }

    /* ...other error sources: clear them; nothing else to do */

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Hmm, careful: PE (parity error) sets RXNE too. FE and NE also. Should we discard on those? Reasonable to check. Actually let's be careful about which flags cause RXNE. On STM32F1/F4 USART: RXNE set when data received. Errors: NE (noise error), FE (frame error), PE (parity error), ORE (overrun). All these are set at the same time as RXNE. Reading DR clears RXNE and the error flags (in F1; on F4 ORE is cleared by reading SR then DR — actually the error sequence: ORE is cleared by a read to SR then read to DR; since we read SR then DR, that's the sequence, good).

Note: in F4 reference manual, ORE is cleared by reading SR followed by reading DR. We read SR into sr first, then read DR — correct order.

Also, one subtlety: if the ISR only triggers on RXNE interrupt (RXNEIE), it's fine.

Also mention: if you use `USART_SR_RXNE` interrupt only, other error flags may set and stall. Consider handling IDLE for variable-length.

Another point: `portYIELD_FROM_ISR` should be called — with modern FreeRTOS versions, `portYIELD_FROM_ISR(x)` where x is `pdTRUE/FALSE` works. Also `portEND_SWITCHING_ISR` older.

Also mention `vTaskDelay` — never allowed in ISR; it would corrupt/cause HardFault or assert.

Also note: the `if` block should not have the delay; also the handler should be as short as possible — ideally use a DMA circular buffer for high baud rates, and mention that if the queue is full the byte is dropped.

Let me also mention the priority configuration snippet as an optional addition — maybe include in code block as a comment, or show separately. The user asked for "complete C code in one code block". I'll give the handler with comments, and maybe include an init function showing priority config. Let me give a full code block that includes the handler plus a brief init function setting priority (optional). Keep it focused: the handler is the main thing; I'll add the priority setup as a short comment/snippet inside the same code block, or separate block. I'll do one code block containing the corrected handler and optionally the NVIC priority setup.

Let me write the explanation of the bugs first, then the code.

Bugs list:
1. `xQueueSend(..., portMAX_DELAY)` in ISR — blocks the whole system. Use `xQueueSendFromISR`.
2. `vTaskDelay(1)` in ISR — illegal; ISRs can't delay; it also makes the ISR sleep and would likely trip the configASSERT / corrupt scheduler state.
3. Missing `pxHigherPriorityTaskWoken` and `portYIELD_FROM_ISR` — even if a FromISR call is made, the higher priority task won't get scheduled until next tick.
4. No handling of overrun/framing/noise errors — RXNE stays set → interrupt storm or lost data; need to read DR to clear; also `SR` read-then-`DR` read is the correct clear sequence for ORE.
5. Interrupt priority must be ≤ (numerically ≥) `configMAX_SYSCALL_INTERRUPT_PRIORITY`; otherwise the FreeRTOS call corrupts critical sections. Also, FreeRTOS's Cortex-M port requires that the priority be set using the same preemption-bit grouping as FreeRTOS.
6. Minor: queue item size must be 1 byte (`sizeof(uint8_t)`), and the queue must be created before enabling the interrupt. Also, the byte must live long enough — it's on the stack, copied synchronously by SendFromISR, so that's fine.
7. Should the ISR clear the interrupt source properly — yes DR read.

Also, potential: use ` BaseType_t xTaskWoken = pdFALSE;` naming. Also consider dropping `portYIELD_FROM_ISR` outside the if — fine to call always.

Also add a note: for high data rates use DMA + idle detection.

I'll write it nicely.

One more consideration: Should I use `xQueueSendFromISR` return value `errQUEUE_FULL`? Just cast to void or ignore; mention byte dropped when full.

Also worth noting: some ports define `portYIELD_FROM_ISR(x)` only; older used `portEND_SWITCHING_ISR`. I'll use `portYIELD_FROM_ISR`.

Write final answer.
</thinking>

## What's wrong

| # | Problem | Why it matters |
|---|---------|----------------|
| 1 | `xQueueSend(..., portMAX_DELAY)` in an ISR | This is the blocking API. If the queue is full it blocks **forever inside the interrupt**, hanging the CPU (or tripping `configASSERT`). Inside an ISR you must use `xQueueSendFromISR()`. |
| 2 | `vTaskDelay(1)` in an ISR | Illegal — an ISR has no task context. It would delay/switch to nowhere and corrupt the scheduler (or assert). It also makes the ISR needlessly long, so bytes get overrun. |
| 3 | No `pxHigherPriorityTaskWoken` + `portYIELD_FROM_ISR()` | Even with the correct API, a task unblocked by the ISR won't run until the next SysTick unless you explicitly request a context switch. |
| 4 | No error-flag handling (`ORE`, `NE`, `FE`, `PE`) | On overrun the receiver stalls / RXNE stays pending → interrupt storm and lost data. The correct clear sequence is *read SR, then read DR*, and the byte must be discarded on error. |
| 5 | Interrupt priority (not visible, but fatal) | Any FreeRTOS `...FromISR` call must run at a priority numerically **≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`** (logically ≤), with the same priority-grouping FreeRTOS was configured for. A "higher" (numerically lower) priority ISR would break critical sections. |
| 6 | Queue geometry | The queue must be created before the IRQ is enabled and its item size must be `sizeof(uint8_t)`, otherwise you corrupt memory. |

## Corrected code

```c
/*
 * USART2 receive interrupt handler.
 *
 * Requirements:
 *   - rx_queue created with item size == sizeof(uint8_t) BEFORE this IRQ is enabled.
 *   - USART2 IRQ priority must satisfy:
 *         NVIC priority >= configMAX_SYSCALL_INTERRUPT_PRIORITY   (numerically)
 *     and use the same preemption-bit grouping FreeRTOS was built with, e.g.:
 *         NVIC_SetPriority(USART2_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
 *
 * The handler only drains the data register and posts to the queue; all
 * processing happens in a task that blocks on xQueueReceive().
 */
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t   sr = USART2->SR;          /* 1st read of the SR/DR clear sequence */

    /* RXNE plus the error flags that come with it */
    if ((sr & (USART_SR_RXNE | USART_SR_ORE |
               USART_SR_NE   | USART_SR_FE  | USART_SR_PE)) != 0U) {

        uint8_t byte = (uint8_t)USART2->DR;   /* read clears RXNE (and, after SR, ORE) */

        if ((sr & (USART_SR_ORE | USART_SR_NE |
                   USART_SR_FE  | USART_SR_PE)) == 0U) {
            /* Clean byte: hand it to the receiver task. If the queue is full
               the byte is dropped -- never block here. */
            (void)xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
        }
        /* On error the byte is discarded; DR has been read, so the flags clear. */
    }

    /* Request a context switch only if we unblocked a higher-priority task. */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

/* Example of the one-off setup that must accompany the handler. */
void USART2_RxStart(QueueHandle_t queue, void (*enable_rx_irq)(void))
{
    rx_queue = queue;                     /* must be created before enabling IRQ */
    enable_rx_irq();                     /* enables RXNEIE + USART2 + NVIC       */

    NVIC_SetPriority(USART2_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    /* Do NOT enable the IRQ before this priority is set. */
}
```

Notes:

- If your FreeRTOS version is older than 10 / uses a different macro name, `portEND_SWITCHING_ISR(xHigherPriorityTaskWoken)` is the equivalent.
- The consumer task should use a finite block time or `portMAX_DELAY` **from task context**, which is perfectly legal:
  `if (xQueueReceive(rx_queue, &byte, portMAX_DELAY) == pdPASS) { ... }`
- At high baud rates this per-byte interrupt can still be too heavy; prefer UART + DMA (circular buffer) with IDLE-line detection and post the completed buffer with `xQueueSendFromISR`.