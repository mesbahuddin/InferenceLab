Done. The handler has three bugs:

**Problems found:**
1. **`xQueueSend(..., portMAX_DELAY)` in an ISR** — the blocking queue API can't be used in interrupt context; waiting forever in an ISR hangs the system.
2. **`vTaskDelay(1)` in an ISR** — `vTaskDelay` is a task-level function; it's illegal from an interrupt and serves no purpose there.
3. **No deferred context switch** — if the queue send unblocks a higher-priority task, the ISR must request a yield via `portYIELD_FROM_ISR()`.

**Corrected handler (`answer.c`):**

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        if (xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken) != pdPASS) {
            /* queue full: drop the byte rather than block forever in an ISR */
        }
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

It compiles cleanly with the given arm-none-eabi-gcc command (`-Wall -Wextra`, no warnings). Explanation is in `answer.md`.