# USART2 NVIC priority for FreeRTOS `xQueueSendFromISR()` calls (STM32F4)

## Allowed values: 5–15

With `configPRIO_BITS = 4`, the STM32F4's 4 implemented NVIC priority bits give 16
priority levels (0–15, where a **lower number = higher urgency**).

`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` defines the **highest-urgency**
(numerically lowest) interrupt that is allowed to call FreeRTOS `FromISR()` APIs.
FreeRTOS masks interrupts at or above that urgency (priority number < 5) inside its
critical sections, so any FreeRTOS kernel object accessed by an ISR must sit at a
numerically **greater than or equal to** priority 5.

Therefore USART2 may use preemption priorities **5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
or 15** (i.e. 5–15 inclusive).

- Priorities **0–4** are *too urgent*: they can preempt FreeRTOS critical sections,
  so if `xQueueSendFromISR()` were called from them, a queue operation could be
  interrupted mid-update by the kernel's own masking logic assumptions —
  `assert_param`/`configASSERT` in FreeRTOS would trigger and behavior would be
  undefined (queue corruption).
- Priority 5 itself is allowed — it is exactly at `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`.
- Any value 6–15 is also safe (lower urgency, still callable from ISRs).

Practical guidance: give the communication interrupt the least urgency it can tolerate,
e.g. a high number like 10–15, so it never preempts more time-critical FreeRTOS-aware
interrupts.

## Exact HAL call

Using the standard STM32F4 HAL default (`NVIC_PRIORITY_BITS_4 = 4`), the preemption
argument is passed unscaled:

```c
/* FreeRTOS-compatible priority: numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (5) */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption priority = 5, subpriority = 0 */
NVIC_EnableIRQ(USART2_IRQn);
```

(Any value 5–15 works for the preemption argument; e.g. `HAL_NVIC_SetPriority(USART2_IRQn, 10, 0);`
is equally valid. Note the common pitfall: the value must NOT be shifted/scaled by the
application — FreeRTOS's `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is expressed in
the same 0–15 units HAL expects.)

## In the ISR

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    /* ... read data ... */
    xQueueSendFromISR(xMyQueue, &byte, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```