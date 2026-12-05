# What is wrong with the original handler

The original handler had three problems, all stemming from using **task-context**
FreeRTOS calls inside an **interrupt (ISR) context**.

## 1. `vTaskDelay(1)` — illegal in an ISR
`vTaskDelay()` can only be called from a task. Inside an ISR it corrupts the
scheduler state and will trip an assertion or crash. There is also no reason to
delay in an ISR — the byte has already been read into the queue.

## 2. `xQueueSend(...)` — wrong API for an ISR
`xQueueSend()` is the blocking, task-only version. ISRs must use the
`FromISR` variants (`xQueueSendFromISR()`), which never block and are safe
inside an interrupt.

## 3. `portMAX_DELAY` — ISR must not block
`portMAX_DELAY` tells FreeRTOS to wait forever. An ISR must never block;
doing so would deadlock the whole system. The ISR variant does not take a
wait time at all. It also requires a `BaseType_t *` "woken" flag so the
scheduler can be told whether a higher-priority task became runnable.

# The corrected handler

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        xQueueSendFromISR(rx_queue, &byte, &xHigherPriorityTaskWoken);

        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

Reading `DR` clears the `RXNE` flag, so the interrupt is acknowledged by the
read itself. The `FromISR` send is non-blocking, and `portYIELD_FROM_ISR()`
requests a context switch only if a task waiting on `rx_queue` was woken and
has higher priority than the interrupted task.