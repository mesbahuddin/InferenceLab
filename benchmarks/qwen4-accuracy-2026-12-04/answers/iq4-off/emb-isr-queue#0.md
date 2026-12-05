## Problems Found

1. **`xQueueSend` with `portMAX_DELAY` inside an ISR** — This is a blocking call that can yield/suspend the calling task. It must never be used in an interrupt context. Use `xQueueSendFromISR` instead.
2. **`vTaskDelay(1)` inside an ISR** — This is a task-level API call that tries to yield the current task. It is completely illegal in an interrupt handler.
3. **No yield check** — After calling any `…FromISR` function, you must check whether a higher-priority task was woken and, if so, request a context switch via `portYIELD_FROM_ISR`.
4. **Missing interrupt-clearing guard** — If the `SR` check passes but the `DR` read doesn't happen (or vice versa), the interrupt can re-fire. The read of `DR` itself clears `RXNE`, so the logic is okay, but the handler should be structured defensively.

## Corrected Handler

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        /* Reading DR clears the RXNE flag */
        uint8_t byte = (uint8_t)USART2->DR;

        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        /* ISR-safe queue send */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        /* Request a context switch if a higher-priority task was woken */
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

### Key changes summarised

| Original (wrong) | Fix | Why |
|---|---|---|
| `xQueueSend(…, portMAX_DELAY)` | `xQueueSendFromISR(…, &xHigherPriorityTaskWoken)` | Non-blocking, ISR-safe variant |
| `vTaskDelay(1)` | **Removed entirely** | Task-level delay is illegal in an ISR |
| *(no yield check)* | `portYIELD_FROM_ISR(…)` | Ensures immediate switch to a higher-priority task that was unblocked |