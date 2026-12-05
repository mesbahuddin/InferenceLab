## Bugs Found

1. **`xQueueSend` with `portMAX_DELAY` inside an ISR** — you must never block inside an interrupt handler. Use `xQueueSendFromISR` (or `xQueueGenericSendFromISR`) and pass the task‑woken‑upon‑return flag.
2. **No context switch requested** — after waking a higher‑priority task from an ISR you need to call `portYIELD_FROM_ISR()` so FreeRTOS can switch to that task immediately upon exit.
3. **`vTaskDelay(1)` inside an ISR** — this function is for *tasks* only; calling it from an interrupt handler is illegal and will corrupt the scheduler or crash.

## Corrected Handler

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        /* Reading DR clears the RXNE flag */
        uint8_t byte = (uint8_t)USART2->DR;

        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        /* ISR-safe queue send — never use the blocking version here */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        /* Request a yield if a higher-priority task was woken */
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

### Why each change matters

| Original call | Replacement | Reason |
|---|---|---|
| `xQueueSend(…, portMAX_DELAY)` | `xQueueSendFromISR(…, &flag)` | The `_FromISR` variant never blocks; it copies data to the queue and optionally unblocks a waiting task. |
| *(missing)* | `portYIELD_FROM_ISR(flag)` | If the unblocked task has higher priority than whatever was running, FreeRTOS needs to switch to it **before** returning from the interrupt. On Cortex-M this typically sets a pending PendSV. |
| `vTaskDelay(1)` | *removed* | Task-level delays are meaningless (and dangerous) inside an ISR; the CPU is not executing a task at that point. |