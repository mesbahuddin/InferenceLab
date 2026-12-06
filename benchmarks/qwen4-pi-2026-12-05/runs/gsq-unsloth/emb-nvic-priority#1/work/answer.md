# USART2 Interrupt Priority on STM32F4 (FreeRTOS, configPRIO_BITS = 4)

## Which NVIC preemption priorities may USART2 use?

**Preemption priority values 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, or 15** — i.e. numerically **greater than or equal to 5**. Priorities **0–4 are forbidden**.

## Why?

- With `configPRIO_BITS = 4`, the STM32F4 NVIC implements 4 priority bits, giving **16 priority levels (0–15)**. On Cortex-M, the NVIC groups bits into **preemption** and **subpriority**; FreeRTOS on the F4 typically uses all 4 bits for preemption and 0 subpriority bits. **Lower number = higher (more urgent) priority.**
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is the **highest (numerically smallest) interrupt priority from which FreeRTOS API functions such as `xQueueSendFromISR()` may legally be called**.
- FreeRTOS uses this threshold to mask critical sections: it raises the BASEPRI mask to priority 5, so interrupts with preemption priority **0–4 remain unmasked** and can preempt FreeRTOS kernel code. If an ISR at priority 0–4 called a kernel function, it could corrupt kernel data structures during a critical section — hence FreeRTOS asserts/fails if an interrupt more urgent than the threshold calls an API function.
- Therefore, because the USART2 handler calls `xQueueSendFromISR()`, its **preemption priority must be numerically ≥ 5** (5 through 15). Any of these values works; 5 is the most common choice (least urgent among allowed, but any value ≥ 5 is safe as long as no other more-urgent ISR needs to preempt it — priority 5 is fine unless another interrupt at priority < 5 must preempt USART2, in which case you'd pick a higher priority number or the same/other allowed value per your system design).

## Exact HAL call

Using **group 4 preemption, 0 subpriority** (the FreeRTOS convention on the F4), the lowest allowed preemption priority:

```c
/* configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 */
/* Lowest-numbered (most urgent) priority that may call FreeRTOS APIs */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

Note on the HAL argument convention: STM32 HAL's `HAL_NVIC_SetPriority(IRQn, PreemptPriority, SubPriority)` shifts the given values into the 4-bit priority bits. With `NVIC_PRIORITYGROUP_4` (4 bits preemption, 0 bits subpriority — the standard FreeRTOS setting, configured via `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`), the values are taken as-is: `(5, 0)` means preemption priority 5, subpriority 0.

Equivalently, the raw priority register value for this configuration would be `5 << 4 = 0x50`.

## Summary

| Item | Value |
|---|---|
| configPRIO_BITS | 4 → 16 levels (0–15), lower = more urgent |
| configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | 5 |
| Allowed USART2 preemption priorities | 5–15 (numerically ≥ 5) |
| Forbidden | 0–4 (would be unmasked during kernel critical sections) |
| HAL call | `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` |