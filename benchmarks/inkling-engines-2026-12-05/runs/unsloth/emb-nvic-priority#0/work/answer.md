# USART2 NVIC priority for `xQueueSendFromISR()`

## Allowed values: 5–15 (numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY)

With `configPRIO_BITS = 4` the NVIC has 16 preemption levels (0 = highest, 15 = lowest).
Because USART2 calls `xQueueSendFromISR()` — an interrupt‑safe ("FromISR") FreeRTOS API — it must run at one of the
priorities that the FreeRTOS Cortex‑M port deliberately leaves inside the kernel's critical‑section masking range:

- **Allowed:** 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
- **Not allowed:** 0, 1, 2, 3, 4

## Why

- The Cortex‑M port of FreeRTOS implements `portENTER_CRITICAL()`/`portEXIT_CRITICAL()` by programming `BASEPRI`
  to `configMAX_SYSCALL_INTERRUPT_PRIORITY`, which is `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)`
  = `5 << 4` = `0x50`.
- On Cortex‑M, `BASEPRI = 0x50` masks every exception whose priority number is **numerically >= 5** (5–15). A kernel
  critical section therefore cannot be interrupted by any ISR in that range.
- ISRs that call interrupt‑safe APIs (e.g. `xQueueSendFromISR()`) must never preempt a kernel critical section — doing so
  would race the kernel's queue/list structures and corrupt state. Hence USART2 must be assigned a priority numerically
  **>= 5**.
- Priorities 0–4 are **not** masked by the kernel critical section, so an ISR running there could preempt the critical
  section while it is updating kernel data. Any such ISR must not touch FreeRTOS at all — not even the FromISR APIs —
  which is why 0–4 are off‑limits for USART2.

Note: while 15 is technically allowed by the numeric rule, in many STM32+FreeRTOS builds priority 15 is reserved for
PendSV/SysTick; in practice a value near the top of the allowed range (e.g. 5–10) is the sensible choice.

## The call

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

(Sub‑priority `0` only affects same‑priority tie‑breaking — it does not affect preemption. Equivalently, you can write
`HAL_NVIC_SetPriority(USART2_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY, 0);` which evaluates to the same
preemption priority, 5.)

Inside the ISR the handler keeps using the FromISR form, e.g.:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* ... receive data ... */
    xQueueSendFromISR(xUART2RxQueue, &c, &xHigherPriorityTaskWoken);

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```
