# NVIC Priority for USART2 with FreeRTOS on STM32F4

## Understanding the Constraint

The critical FreeRTOS rule is:

> **Any interrupt that calls a FreeRTOS `FromISR()` API function must have a preemption priority that is numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e., logically lower or equal priority).**

This exists because FreeRTOS enters a critical section (masking interrupts) inside its `FromISR()` functions. If a higher-priority interrupt (numerically lower value) fires *during* that critical section and also calls a FreeRTOS API, it could corrupt kernel data structures. FreeRTOS relies on the NVIC hardware masking to guarantee those APIs are never preempted by another FreeRTOS-aware ISR.

## Determining the Valid Range

With the STM32F4's NVIC:

| Parameter | Value |
|---|---|
| `configPRIO_BITS` | 4 |
| Total priority levels | 16 (0 through 15) |
| `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` | 5 |
| **Valid preemption priorities for USART2** | **5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15** |

- **Priorities 0–4** are *above* the FreeRTOS threshold. ISRs at these levels **cannot** call any `FromISR()` API — they are never masked by FreeRTOS critical sections.
- **Priority 5** is the highest (most urgent) priority that is safe for calling `xQueueSendFromISR()`.
- **Priorities 6–15** are progressively lower urgency but also safe.

> **Note:** On STM32F4, the lower 4 bits are implemented as the *sub-priority* (subbits). The preemption priority occupies the upper bits. When you pass a value to `HAL_NVIC_SetPriority()`, it is automatically shifted into the correct bit positions by the HAL.

## Choosing a Priority

A good practice is to pick a priority that:
1. Is ≥ 5 (required for FreeRTOS API safety).
2. Leaves room for other FreeRTOS-aware ISRs at different urgency levels.
3. Leaves priorities 0–4 free for hard real-time ISRs that never touch FreeRTOS.

A common choice is **priority 5** (the most urgent FreeRTOS-safe level) if USART2 is latency-sensitive, or something like **6–8** if other FreeRTOS ISRs need to be higher.

## The Exact HAL Call

```c
/*
 * configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5
 *
 * Preemption priority 5 is the highest (most urgent) level allowed
 * for interrupts that call FreeRTOS FromISR() APIs.
 *
 * On STM32F4 with 4 priority bits, HAL_NVIC_SetPriority() expects
 * the *unshifted* logical values (0–15) and handles bit placement internally.
 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
//                   ^^^^^^^^^  ^  ^
//                   IRQ        |  sub-priority (0 = highest sub-urgency)
//                   preemption priority = 5 (meets FreeRTOS threshold)

HAL_NVIC_EnableIRQ(USART2_IRQn);
```

### What happens internally

`HAL_NVIC_SetPriority()` calls `NVIC_SetPriority()`, which left-shifts the 4-bit preemption value into bits [7:4] of the 8-bit priority register:

```
Priority register byte:  [PRIO_BITS=5 << 4 | SUB=0]  =  0x50
```

## Summary

| Priority (preemption) | Can call `xQueueSendFromISR()`? | Reason |
|---|---|---|
| 0–4 | **No** | Above FreeRTOS threshold — not masked by `taskENTER_CRITICAL()` |
| **5** | **Yes** ← most urgent safe option | Exactly at `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` |
| 6–15 | **Yes** | Below threshold — always masked during FreeRTOS critical sections |

**Use priority 5** (or any value 5–15) for USART2. The call `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0)` gives it the highest urgency that is still safe for FreeRTOS API calls.