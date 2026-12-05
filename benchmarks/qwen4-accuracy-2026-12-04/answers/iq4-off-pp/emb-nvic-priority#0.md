# STM32F4 NVIC Priority for FreeRTOS ISR Communication

## The Rule

FreeRTOS on Cortex-M requires that **any interrupt calling `xxxFromISR()` functions must have a preemption priority numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`** (i.e., logically lower or equal priority).

- `configPRIO_BITS = 4` → priorities range **0 to 15**
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`

## Valid Preemption Priority Values

| Priority | Allowed? | Reason |
|----------|----------|--------|
| 0–4 | ❌ No | Too high — FreeRTOS kernel is not reentrant-safe above this threshold; calling FromISR APIs would corrupt critical sections |
| **5–15** | ✅ Yes | Numerically ≥ 5, so these can safely call FreeRTOS ISR functions |

## Why?

FreeRTOS uses `configMAX_SYSCALL_INTERRUPT_PRIORITY` to set the BASEPRI register inside its critical sections. Interrupts with a priority *numerically lower* (logically higher) than this threshold are **masked** during kernel operations. If such an interrupt fired and called a FreeRTOS API, it would race against a non-reentrant kernel data structure.

By enforcing priority ≥ 5, those interrupts are properly blocked during critical sections, guaranteeing safe queue access.

## The Exact Call

On STM32F4, `HAL_NVIC_SetPriority()` takes `(IRQn, PreemptPriority, SubPriority)` where values are shifted left to fill the implemented bits:

```c
/* USART2 global interrupt — preemption priority 5, subpriority 0 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

This sets the NVIC register bits so that `HAL_NVIC_GetPriority()` returns `(5 << 4) | (0 << 0) = 0x50`, and FreeRTOS interprets this as preemption priority **5** — the highest (logically) allowed while still being able to call `xQueueSendFromISR()`.

## Summary

```
Allowed NVIC preemption priorities: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
Recommended (safest highest):       5

HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```