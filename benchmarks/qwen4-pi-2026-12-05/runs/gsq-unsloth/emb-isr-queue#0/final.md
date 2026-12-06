Done. The task is complete and verified.

**Bugs found in the original handler** (`answer.md` has the full explanation):

1. **`xQueueSend(..., portMAX_DELAY)` in an ISR** — a blocking call with an infinite timeout is illegal in interrupt context; it must be `xQueueSendFromISR`.
2. **`vTaskDelay(1)` in an ISR** — an ISR can't delay/yield directly; this corrupts scheduler state.
3. **No deferred context switch** — if the queue send wakes a higher-priority task, the handler must request a yield via `portYIELD_FROM_ISR` when the interrupt exits.
4. **Error flags (FE/NE/PE) not cleared** — can cause repeated interrupt firing.

**Corrected handler** (`answer.c`, starts with `#include "board.h"`):

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE (and ORE via SR/DR sequence) */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    if (USART2->SR & (USART_SR_FE | USART_SR_NE | USART_SR_PE)) {
        (void)USART2->DR;
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

It compiles cleanly for the Cortex-M4 target with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings).