# What was wrong

1. **`xQueueSend()` called from an interrupt handler.** This is the *task-safe* version: it can block (with `portMAX_DELAY`, block forever) and takes scheduler locks that are not ISR-safe. Calling it from an ISR can deadlock or corrupt kernel state. The ISR variant `xQueueSendFromISR()` must be used, together with a `BaseType_t *pxHigherPriorityTaskWoken` out-parameter.

2. **`vTaskDelay(1)` called from an interrupt handler.** Delays belong to task context only; there is no running task to suspend inside an ISR. It is simply illegal (and pointless here — nothing is gained by waiting inside the handler).

3. **No ISR yield after unblocking a task.** If the queue send wakes a higher-priority task, the ISR must request a context switch via `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` so the woken task runs immediately on ISR exit instead of waiting for the next tick.

Minor point: reading `SR` then `DR` correctly clears RXNE (the read pair does the SR read + DR read sequence the reference manual requires); the code keeps that order.

# Corrected handler (answer.c)

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```