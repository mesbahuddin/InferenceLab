## Problems Found

1. **`portMAX_DELAY` in an ISR** — This is the critical bug. `portMAX_DELAY` blocks the caller indefinitely, but an ISR is *not* a task and must never block. The correct call is `xQueueSendFromISR`, which returns a flag indicating whether a higher-priority task was woken.

2. **`vTaskDelay(1)` in an ISR** — `vTaskDelay` is a task-level API that puts the *current task* to sleep. It is completely invalid inside an interrupt handler.

3. **No yield check** — After waking a higher-priority task with `xQueueSendFromISR`, you must call `portYIELD_FROM_ISR()` so the scheduler can context-switch before leaving the ISR.

4. **No handling of other SR flags** — If an error flag (ORE, FE, NE) sets RXNE, reading DR clears RXNE but the error flag may remain set, potentially causing a stuck interrupt. (Secondary concern, but good practice.)

## Corrected Handler

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;          /* reading DR clears RXNE */
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

**Key changes:**

| Before (wrong) | After (correct) |
|---|---|
| `xQueueSend(…, portMAX_DELAY)` | `xQueueSendFromISR(…, &xHigherPriorityTaskWoken)` |
| `vTaskDelay(1)` | *(removed — not valid in an ISR)* |
| *(no yield)* | `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` |

`portYIELD_FROM_ISR` is a macro that expands to nothing on most Cortex-M ports (the PendSV is already triggered by the hardware), but it is required for correctness and portability.