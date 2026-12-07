# USART2 NVIC priority with FreeRTOS (STM32F4)

## Answer

USART2 may use NVIC preemption priorities **5 through 15** (inclusive). Priorities **0 through 4 are forbidden** because the handler calls `xQueueSendFromISR()`.

## Why

- The STM32F4 implements 4 priority bits (`configPRIO_BITS = 4`), so there are 16 levels, 0 (highest urgency) to 15 (lowest). On Cortex-M, a **numerically lower** value means a **logically higher** priority.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is shifted into the implemented top bits: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (8 - 4) = 0x50`. FreeRTOS writes this value to `BASEPRI` when entering critical sections, which masks every interrupt with priority 5..15 while kernel data structures are being modified.
- Any ISR that calls a FreeRTOS `...FromISR()` API must therefore have priority **numerically >= 5**, so it is guaranteed to be masked during kernel critical sections. An ISR at 0..4 is never masked by `BASEPRI`, so it could preempt the kernel in the middle of updating a queue/list and corrupt it.
- With `configASSERT()` defined, `vPortValidateInterruptPriority()` (called inside `xQueueSendFromISR()`) catches this misconfiguration and asserts if the priority is 0..4.
- Priorities 0..4 remain usable only for ISRs that never call FreeRTOS APIs (they get zero kernel-induced latency).
- Also required: all priority bits must be preemption bits (`NVIC_PRIORITYGROUP_4`, i.e. no sub-priority bits), which is what FreeRTOS expects on Cortex-M; the STM32 HAL sets this in `HAL_Init()`, but make sure nothing changes it. Note the HAL default of priority 0 for peripheral interrupts is **not** valid here.

## Code

```c
/* Ensure all 4 bits are preemption priority (FreeRTOS requirement) */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

/* USART2: priority 6 (any value 5..15 is valid; 5 is the highest allowed) */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

`HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` would also be valid if USART2 needs the highest priority permitted for an API-calling ISR. The sub-priority argument is 0 because with `NVIC_PRIORITYGROUP_4` there are no sub-priority bits.