# FreeRTOS Interrupt Priority on STM32F4 — USART2

## Understanding the Priority Landscape

On the STM32F4 with 4 priority bits (`configPRIO_BITS = 4`), the NVIC provides **16 priority levels (0–15)**, where:

- **0 = highest priority** (most preemptive)
- **15 = lowest priority** (least preemptive)

FreeRTOS on Cortex-M uses a **binary semaphore** rule: any interrupt that calls a FreeRTOS `FromISR` API **must have a priority level that is numerically equal to or greater than** `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`.

> "Numerically greater" = same number or higher number = **lower or equal actual interrupt priority**.

## Why This Constraint Exists

FreeRTOS on Cortex-M masks interrupts at priority level `configMAX_SYSCALL_INTERRUPT_PRIORITY` (numerically 5) inside its critical sections using `BASEPRI`. The key insight:

| NVIC Priority Value | Actual Interrupt Priority | Can call `FromISR`? | Reason |
|---|---|---|---|
| 0–4 | Higher than FreeRTOS threshold | **No** | These interrupts are **NOT masked** by BASEPRI. If they ran during a FreeRTOS critical section, they could corrupt kernel data structures. FreeRTOS has no way to defer them. |
| **5–15** | Equal to or lower than threshold | **Yes** | These interrupts **ARE masked** by BASEPRI during critical sections. FreeRTOS guarantees safe access to kernel structures. |

Since `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, the USART2 ISR **must use a priority value of 5 through 15**.

## The Exact Call

Any value from 5–15 works. A typical choice is to give it a mid-range priority (not the highest syscall-allowed, to avoid starving lower-priority ISRs):

```c
/* configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5
 * configLIBRARY_LOWEST_INTERRUPT_PRIORITY     = 15
 *
 * USART2 must be in [5, 15].  Picking 6 as a reasonable value:
 */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
/*                                  ^  ^
 *                                  |  +-- subpriority (0, unused for preemption)
 *                                  +----- preemption priority (6 ≥ 5 ✓)
 */
```

> **Note:** The subpriority (second argument) is ignored on Cortex-M when FreeRTOS uses `BASEPRI`-based masking — only the **preemption priority bits** matter. Setting it to 0 is conventional.

## Summary

- **Valid NVIC preemption priority values for USART2:** **5, 6, 7, 8, 9, 10, 11, 12, 13, 14, or 15**
- **Forbidden:** 0–4 — these would bypass FreeRTOS's BASEPRI masking and risk corrupting the kernel
- **The call:** `HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);` (any value in 5–15 is correct; 6 is a practical choice)