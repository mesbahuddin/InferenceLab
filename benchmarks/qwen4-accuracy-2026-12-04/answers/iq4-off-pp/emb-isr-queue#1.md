## Problems Found

1. **`portMAX_DELAY` used in an ISR** — This can block forever. ISRs must never block; use `0` timeout (or at most a very short tick).
2. **`vTaskDelay(1)` inside the ISR** — Calling any FreeRTOS *delaying* API from an interrupt context is illegal. It will either corrupt the scheduler or trigger a hard fault.
3. **Wrong "FromISR" API** — `xQueueSend()` must be replaced with `xQueueSendFromISR()`, and the yield flag / task-wakeup must be handled so the scheduler knows a higher-priority task may need to run immediately after exiting the ISR.

## Corrected Handler

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        uint8_t byte = (uint8_t)USART2->DR;   /* reading DR clears RXNE */

        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

### Why each change matters

| Original | Fix | Reason |
|---|---|---|
| `xQueueSend(…, portMAX_DELAY)` | `xQueueSendFromISR(…, 0 / &woken)` | ISRs must never block; the `_FromISR` variant is safe to call at interrupt level. |
| *(missing)* yield flag | `&xHigherPriorityTaskWoken` + `portYIELD_FROM_ISR()` | If unblocking a higher-priority task, this requests a context switch at the end of the ISR so the data is consumed as soon as possible. |
| `vTaskDelay(1)` | *(removed)* | Delaying APIs are illegal in interrupt context — they manipulate scheduler lists that are not re-entrant from ISRs. |