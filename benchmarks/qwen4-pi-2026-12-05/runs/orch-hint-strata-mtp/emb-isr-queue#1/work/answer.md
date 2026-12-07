# Bugs in the original USART2 receive ISR

Original handler:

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

## 1. Blocking `xQueueSend(..., portMAX_DELAY)` inside an ISR

**Problem:** `xQueueSend` is the *task* API. It may block and attempt to place
the calling task on a blocked list. Calling it from an interrupt handler is
illegal in FreeRTOS: there is no task context to block, and on many ports it
corrupts the queue/task lists or triggers an assert. An ISR must never wait.

**Fix:** Use `xQueueSendFromISR()`, which is safe in interrupt context. Its
third argument becomes a `BaseType_t *xHigherPriorityTaskWoken` out-parameter
that tells us whether unblocking a queue-receiving task requires a context
switch.

## 2. Missing `portYIELD_FROM_ISR()`

**Problem:** If `xQueueSendFromISR` wakes a task whose priority is higher than
(or equal to) the task that was interrupted, the switch must happen *before
returning* from the ISR. The original handler never requests a yield, so the
woken task would not run until the next tick/schedule point, adding latency or
breaking real-time expectations.

**Fix:** Pass `&xHigherPriorityTaskWoken` (initialized to `pdFALSE`) to
`xQueueSendFromISR` and call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at
the end of the handler. The macro only actually switches context when the flag
is `pdTRUE`.

## 3. `vTaskDelay(1)` inside an ISR

**Problem:** `vTaskDelay` puts the *current* task to sleep for one tick. From
an ISR there is no current task to delay, and the call either asserts or
corrupts the scheduler state. It also serves no purpose in a receive path —
there is nothing to "pace" — and it would waste CPU inside the handler.

**Fix:** Removed entirely. Nothing should block or delay in an ISR.

## 4. Receive-error conditions not handled

**Problem:** The handler only checks `RXNE`. On STM32, when a framing error
(FE), noise error (NE), or overrun error (ORE) accompanies a received byte,
`RXNE` still fires and `DR` still holds the corrupted byte. The original code
would push garbage into the queue. Worse, with **ORE** set, the peripheral
stops delivering further bytes (RXNE stops being raised for new data), so if
ORE is never cleared the receiver can latch up permanently — and you can't
even clear ORE reliably without the SR→DR read sequence.

**Fix:** The correct STM32 clear sequence is: read `SR`, then read `DR`. The
fixed handler reads `SR`/`DR` (clearing RXNE and the accompanying error flags)
and, if `ORE | FE | NE | PE` was set, **discards** the byte instead of queueing
it. This keeps the queue clean and guarantees ORE is cleared so reception
continues. (Reading `DR` alone also clears the flags; the `SR` read is done so
the flags can be inspected.)

## Other notes (not strict bugs but improved)

- The queue-full case: if `xQueueSendFromISR` returns non-`pdPASS` (queue is
  full, and we obviously cannot block), the byte is dropped rather than
  hanging the interrupt.
- Only one byte is handled per interrupt entry. This is fine: RXNE is a level
  condition tied to the data register, and the next pending byte raises the
  interrupt again. The handler is kept minimal and does not spin on `SR`,
  which is the right ISR style.

## Resulting handler (see `answer.c`)

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint32_t sr = USART2->SR;

    if ((sr & USART_SR_RXNE) != 0UL) {
        uint8_t byte = (uint8_t)USART2->DR;   /* SR-then-DR clears RXNE + errors */

        if ((sr & (USART_SR_ORE | USART_SR_FE | USART_SR_NE | USART_SR_PE)) != 0UL) {
            (void)byte; /* error byte discarded; flags cleared */
        } else if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* queue full: drop the byte, never block in an ISR */
        }
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```