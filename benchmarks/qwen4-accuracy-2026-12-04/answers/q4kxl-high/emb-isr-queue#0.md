<thinking>
The user asks: what's wrong with this USART2 receive interrupt handler under FreeRTOS on Cortex-M4. Issues:

1. `xQueueSend` with `portMAX_DELAY` from an ISR — illegal; must use `xQueueSendFromISR` (or `xQueueGenericSendFromISR`) and handle `pxHigherPriorityTaskWoken` and call `portYIELD_FROM_ISR()` / `taskYIELD_IF_USING_PREEMPTION()`.
2. `vTaskDelay(1)` in an ISR — illegal; blocks, uses tickless/SysTick-based delay, will hang/crash. Remove.
3. Not checking/clearing the interrupt source properly — should check the interrupt enable bits and clear flags; reading DR clears RXNE, but must handle error flags (ORE, FE, NE, PE) — if ORE set, reading DR won't clear it, and errors cause interrupt storm. Also should clear the overrun condition. Should also handle other interrupts (TXE/TC) or at least not leave the interrupt pending → infinite interrupt loop.
4. Missing check whether queue was created/scheduler running — optional; also need to not use the API before scheduler start.
5. Not disabling/enabling interrupts around queue access isn't needed because FromISR variants handle it.
6. `portMAX_DELAY` in ISR - even FromISR version doesn't block, it just fails, but conceptually use 0.
7. Should declare variables as volatile where needed (byte is local, fine).
8. The handler should read DR exactly once; and should verify SR check ordering.

Also the ISR should ideally be short; consider using a DMA/ring buffer.

Also missing: `portYIELD_FROM_ISR` macro (Cortex-M4 port: `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`).

Let me write corrected code.

```c
/* Queue handle - assumed declared elsewhere:
 * QueueHandle_t rx_queue;
 */

void USART2_IRQHandler(void)
{
    uint32_t sr  = USART2->SR1;   /* STM32F0/F3/L4 style SR1 */
    uint32_t dr  = USART2->DR;    /* read clears RXNE, also gathers error flags */
    (void)dr;
    ...
}
```

Hmm, which register naming? The original uses `USART2->SR` and `USART_SR_RXNE` which is ST Standard Peripheral Library style (STM32F1). In the SPL, `USART_SR_RXNE` is defined and `USART2->SR`. Actually SPL defines `USART_FLAG_RXNE`. `USART_SR_RXNE` is defined in stm32f10x.h? Let's keep generic: keep their names but note the variant. I'll use their style with `USART2->SR`, `USART_SR_RXNE`, `USART_SR_ORE`, `USART_SR_FE`, `USART_SR_NE`, `USART_SR_PE`, and DR read clears RXNE.

I'll write a generic version and note comments for STM32 variants (SR1/SR2 vs SR). Let me write:

```c
void USART2_IRQHandler(void)
{
    /* Read SR once, then DR: the DR read clears RXNE (and latches error flags). */
    uint32_t sr   = USART2->SR;
    uint8_t  data = (uint8_t)USART2->DR;   /* always read DR -> clears RXNE */

    /* Overrun / framing / noise / parity: data is garbage, just drop it and
       make sure the source is cleared so we don't re-enter forever. */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        /* reading DR above already re-synchronised the receiver on F1;
           on newer cores clear via ICR / ICN clearing sequence. */
        return;   /* do not queue corrupted bytes */
    }

    if (sr & USART_SR_RXNE) {
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        if (xQueueReceive... 
```

Wait: use `xQueueSendFromISR(rx_queue, &data, &xHigherPriorityTaskWoken)`; if queue full, drop byte (that's the policy) — count errors maybe.

Then `portYIELD_FROM_ISR(xHigherPriorityTaskWoken);` — must be called even if we dropped the byte? It's fine to call unconditionally at end. But if we `return` early on error, we don't need to call yield; but if interrupt source not cleared, we could loop. On F1, ORE is cleared by the DR read (STMs read SR then DR clears ORE), so fine.

Careful: reading DR when RXNE isn't set but error flag set: on F1, reading DR after ORE... Actually on F1, the ORE bit is cleared by the sequence: read SR then read DR. So reading DR unconditionally is the safe approach. But if neither RXNE nor errors, we'd read garbage from DR — harmless-ish. Better: structure to read DR only when RXNE or error flag set.

Let me structure:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t   sr = USART2->SR;

    /* RXNE, or any of the "data related" error flags: DR must be read to
       clear the condition, otherwise we would re-enter this ISR forever. */
    if (sr & (USART_SR_RXNE | USART_SR_IDLE | USART_SR_ORE |
              USART_SR_PE   | USART_SR_FE   | USART_SR_NE))
```

Hmm IDLE would be a separate case. Keep it simpler: handle RXNE and errors.

Let me finalize:

```c
/* Assumed, from your existing code:
 *  QueueHandle_t rx_queue;
 *  USART2 clock + RXNE interrupt (IDTE/RXNEIE) already enabled.
 */

void USART2_IRQHandler(void)
{
    uint32_t   sr      = USART2->SR;          /* one snapshot of the status */
    BaseType_t xWoken  = pdFALSE;

    /* --- error conditions: data in DR is not usable ------------------ */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
    {
        (void)USART2->DR;      /* DR read = clear sequence, resyncs receiver */
        rx_error_count++;      /* optional: your own error counter        */
        return;                /* nothing to queue, flag now cleared      */
    }

    /* --- normal received byte ---------------------------------------- */
    if (sr & USART_SR_RXNE)
    {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */

        /* FromISR variant, no blocking, no ticks, safe in an ISR.
           Timeout 0: if the queue is full we drop the byte. */
        (void)xQueueSendFromISR(rx_queue, &byte, &xWoken);
    }

    /* Let the scheduler switch to a task that is now unblocked, if any. */
    portYIELD_FROM_ISR(xWoken);
}
```

Note: `return` before portYIELD — fine since xWoken is pdFALSE.

Also, if you want a notification-based approach or `xQueueSendFromISR` returns pdFAIL when full — mention overflow policy.

Additional considerations to mention:
- If using STM32F0/L4/G0 etc., register is SR1 and the clear is via ICR: `USART2->ICR = USART_ICR_ORECF | ...`. I could add a variant note or compile-time ifdefs. Perhaps add a short note in prose plus optional code. Keep code with their naming but add note.

Also mention: don't call any `FromISR` API before scheduler starts, and the handler must be in RAM/flash appropriately (not needed).

Also mention: `vTaskDelay` in ISR corrupts the scheduler — it modifies the calling (ISR) stack's local copy of xNextTaskUnblockTime... Actually vTaskDelay from ISR calls vTaskPlaceOnEventList and portDISABLE_INTERRUPTS... It would corrupt and likely hang. Also with the Cortex-M port, SysTick handler priorities; using configMAX_SYSCALL_INTERRUPT_PRIORITY: FreeRTOS API from ISR requires interrupt priority to be numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY (i.e., logically lower priority). That's an important point too! If USART2 IRQ priority is too high (numerically lower), calling FreeRTOS APIs is illegal. Mention it.

Also mention: `portMAX_DELAY` semantics wrong. And `vTaskDelay(1)` adds a 1-tick artificial delay in the ISR, killing throughput.

Also mention priority of SysTick must be lower than or equal... Actually requirement: interrupt that calls FreeRTOS FromISR functions must have priority at or below (numerically >=) configMAX_SYSCALL_INTERRUPT_PRIORITY, and configPRIO_BITS handling.

Also could suggest ring buffer + task notification as a lighter alternative.

Let me also give the alternative "deferred" version maybe. Keep answer concise but complete: list bugs, then one code block with corrected handler (plus optional error counter). The question says "Give the complete C code in one ```c code block." So provide a single code block containing the corrected handler, with declarations. I'll include the queue declaration commented/assumed and possibly the overflow counter as static.

I'll write it as a self-contained block with includes guarded by comments.

Let me write final answer: bug list then code block.

I might add compile-time handling for SR1/ICR variants inside the same block using #if defined(USART_SR_ORE) etc. That may be a nice touch but risks confusion. I'll add a small note in prose and keep the code clean; maybe include a `/* For STM32F0/L4/G0/H7: SR1/ICR instead of SR */` comment.

Write it.
</thinking>

## What's wrong

| # | Bug | Why it matters |
|---|-----|----------------|
| 1 | `xQueueSend(rx_queue, &byte, portMAX_DELAY)` called from an ISR | This is the blocking task version. It can put the *caller* on a delayed/blocked list and disable/enable interrupts assuming it's a task context. From an ISR it corrupts the scheduler state and is explicitly forbidden. You must use `xQueueSendFromISR()` (and `portMAX_DELAY` is meaningless there — a queue is never "waited on" in interrupt context, so use `0`). |
| 2 | `vTaskDelay(1)` inside the ISR | Completely illegal in an interrupt handler: it touches the current task's control block (which is actually an ISR stack), calls `portDISABLE_INTERRUPTS()`/scheduler code, and delays for a tick — the CPU sits in the ISR and everything stalls. Interrupt handlers must do the minimum and return. |
| 3 | No `pxHigherPriorityTaskWoken` / `portYIELD_FROM_ISR()` | If unblocking the reader task makes it higher priority than what was interrupted, the yield never happens; the byte is delivered a whole tick late instead of immediately. |
| 4 | Error flags (ORE / FE / NE / PE) are ignored | On an overrun (`ORE`) the byte you read is garbage, and on some families the flag isn't cleared by the DR read alone → you queue corrupt data and/or re-enter the ISR forever (interrupt storm). You must consume DR and clear the flag(s). |
| 5 | No handling of "nothing to do" case | The handler reads SR but doesn't guarantee the pending source is cleared, so a spurious/other USART interrupt can loop forever. |
| 6 | IRQ priority not constrained | Any interrupt that calls a `…FromISR()` API must have a priority numerically **≥** `configMAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. logically ≤ FreeRTOS' max syscall priority), otherwise FreeRTOS' critical sections can mask it inconsistently and the queue gets corrupted. |

Fixes: use the `FromISR` API, pass `&xHigherPriorityTaskWoken` and end with `portYIELD_FROM_ISR()`, drop `vTaskDelay()`, always read DR exactly once to clear RXNE, discard/handle error-flagged bytes, and never block.

## Corrected handler

```c
/* ------------------------------------------------------------------
 * Assumptions (already present in your project):
 *   - #include "FreeRTOS.h" and #include "queue.h"
 *   - QueueHandle_t rx_queue;   created with xQueueCreate(...)
 *   - USART2 clocked, RXNE interrupt (USART_IT_RXNE / RXNEIE) enabled
 *   - The USART2 NVIC priority is numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY
 *   - Only called after the scheduler is running (FreeRTOS FromISR APIs are
 *     not safe before vTaskStartScheduler()).
 * ------------------------------------------------------------------ */

static volatile uint32_t rx_dropped_count;   /* queue-full / framing errors */

void USART2_IRQHandler(void)
{
    uint32_t   sr     = USART2->SR;              /* single snapshot of status  */
    BaseType_t xWoken = pdFALSE;

    /* ---- 1. Receiver errors: the byte in DR is not valid -----------------
       Reading DR clears RXNE and completes the clear sequence for
       ORE/FE/NE/PE, so the interrupt source really is removed here.
       (Newer cores - STM32F0/L4/G0/H7 - use USART2->SR1 plus
        USART2->ICR = USART_ICR_ORECF | USART_ICR_FECF | ... instead.)      */
    if (sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE))
    {
        (void)USART2->DR;            /* consume -> clears flags, resyncs RX  */
        rx_dropped_count++;
        return;                      /* nothing valid to queue               */
    }

    /* ---- 2. Normal received byte ---------------------------------------- */
    if (sr & USART_SR_RXNE)
    {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */

        /* Non-blocking, ISR-safe queue post. Timeout 0: if the queue is
           full we drop the byte (policy choice) instead of blocking. */
        if (xQueueSendFromISR(rx_queue, &byte, &xWoken) != pdTRUE)
        {
            rx_dropped_count++;       /* overflow: count it, data lost */
        }
    }

    /* ---- 3. If unblocking a task made it the highest ready task, switch */
    portYIELD_FROM_ISR(xWoken);        /* = taskYIELD_IF_USING_PREEMPTION() */
}
```

Notes:

* The handler is now O(a few instructions), returns unconditionally, and clears its interrupt source on every path — no storm, no blocking.
* `portYIELD_FROM_ISR()` is only reached when a queue post actually happened; the early `return` path leaves `xWoken == pdFALSE`, so no yield is needed.
* If you don't want per-byte queue overhead, a common alternative is to fill a lock-free ring buffer in the ISR and use `vTaskNotifyGiveFromISR()` / a direct-to-task notification, but the queue version above is the direct, correct replacement for your code.
* On STM32F0/L4/G0/H7 style peripherals, replace `USART2->SR` with `USART2->SR1` and clear error flags with `USART2->ICR = ...` after reading `DR`.