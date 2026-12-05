# USART2 NVIC Priority for FreeRTOS `xQueueSendFromISR()`

## Reasoning

On Cortex-M (STM32F4), priority levels with **configPRIO_BITS = 4** give 2⁴ = 16 levels (0–15), and — like all ARM NVIC priorities — a **larger numerical value means a lower (less urgent) priority**.

FreeRTOS's rule: an interrupt handler may call `FromISR()` APIs (like `xQueueSendFromISR()`) **only if its priority is numerically greater than or equal to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**, i.e. its priority is *equal to or lower* than the max-syscall priority. This is because FreeRTOS protects its kernel data structures (and defers context switches via `PendSV`) at that interrupt-priority threshold; any interrupt that can preempt FreeRTOS-managed interrupts (numerically smaller priority value) could corrupt the kernel or be missed during a critical section.

With `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`:

- ❌ **Priorities 0–4** — these are *more urgent* than the threshold. They can preempt the kernel and are **not allowed** to call FreeRTOS API functions.
- ✅ **Priorities 5–15** — these are equal to or less urgent than the threshold, so the kernel can safely block/defer them. `xQueueSendFromISR()` is permitted.

## Answer

USART2 may use NVIC preemption priority values **5 through 15** (any value ≥ 5). It must not use 0–4, because those interrupts are higher priority than the maximum syscall interrupt priority and FreeRTOS cannot guarantee safe kernel access from handlers at those levels.

## Exact HAL call

Using priority 5 (the most urgent allowed value, giving USART2 the best latency headroom) and subpriority 0:

```c
/* configPRIO_BITS = 4 -> all 4 bits are preemption, 0 bits subpriority.
   With NVIC_PRIORITYGROUP_4, HAL passes the values straight to the NVIC. */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Notes:

- With `NVIC_PRIORITYGROUP_4` (4 preemption bits, 0 subpriority bits — matching `configPRIO_BITS = 4`), the preemption argument is passed directly to the NVIC, so `5` is the library value.
- If your `FreeRTOSConfig.h` sets `configASSERT` to check ISR priorities, any priority 0–4 calling `xQueueSendFromISR()` would trip the assert — consistent with the rule above.
- Inside the handler you must still pass `&pxHigherPriorityTaskWoken` to `xQueueSendFromISR()` and call `portYIELD_FROM_ISR()` if it is set.

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* ... read data from USART2 ... */
    xQueueSendFromISR(xMyQueue, &byte, &xHigherPriorityTaskWoken);

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```