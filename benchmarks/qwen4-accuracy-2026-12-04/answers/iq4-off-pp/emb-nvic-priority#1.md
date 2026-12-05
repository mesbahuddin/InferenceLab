# STM32F4 FreeRTOS Interrupt Priority Analysis

## Understanding the Priority Scheme on Cortex-M4 (STM32F4)

The Cortex-M4 NVIC packs priority into **4 bits** (`configPRIO_BITS = 4`), stored in the **upper 4 bits** of the 8-bit priority register. The remaining lower 4 bits are always zero.

This means actual hardware priority values range from `0x00` to `0xF0` in steps of `0x10`, which map to **preemption priority levels 0 through 15**:

| Preemption Priority | Hardware Register Value |
|---|---|
| 0 | 0x00 (highest) |
| 1 | 0x10 |
| 2 | 0x20 |
| ... | ... |
| 5 | 0x50 |
| ... | ... |
| 15 | 0xF0 (lowest) |

## The FreeRTOS Constraint

FreeRTOS on Cortex-M uses **basepri masking** to protect critical sections. `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` means:

> **Any interrupt that calls a FreeRTOS "FromISR" API function must have a preemption priority number ≥ 5.**

The reason: FreeRTOS sets `BASEPRI = 5 << 4 = 0x50` inside critical sections. This masks (blocks) all interrupts with numerically lower priority values (0–4). If an interrupt with priority < 5 could fire during a critical section and call `xQueueSendFromISR()`, it would corrupt the kernel's internal state — because FreeRTOS assumes those higher-priority interrupts can *never* execute while it's in a critical section.

## Valid Preemption Priorities for USART2

Since USART2 calls `xQueueSendFromISR()`:

> **USART2 must use preemption priority values 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, or 15.**

In practice, you choose the **lowest numerical value ≥ 5** that still meets your real-time deadline — giving it the highest urgency among allowed interrupts. For a typical UART receive interrupt, priority **5** is the natural choice (highest allowed).

## The Exact HAL Call

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
//                   IRQn         Preemption  Subpriority
```

- **Preemption = 5**: the minimum value permitted for a FreeRTOS-aware interrupt, giving USART2 the highest possible preemption priority within the allowed range.
- **Subpriority = 0**: no sub-priority grouping needed (with `configPRIO_BITS = 4`, all 4 bits are available for preemption when using `NVIC_PRIORITYGROUP_4`).

## Why Not Lower Values?

| Priority | Allowed? | Reason |
|---|---|---|
| 0–4 | ❌ No | These can fire *during* FreeRTOS critical sections. Calling `xQueueSendFromISR()` from them would corrupt kernel data structures. |
| **5** | ✅ Yes | FreeRTOS masks with BASEPRI=0x50, so priority 5 is the **highest unmasked level** — safe to call FromISR APIs. |
| 6–15 | ✅ Yes | Also safe, but lower urgency than 5. |

## Summary

The boundary at 5 exists because `BASEPRI` masking blocks everything numerically below it. Any interrupt that touches the FreeRTOS kernel must sit **at or above** that threshold so it is guaranteed to be blocked during critical sections — which is exactly the guarantee FreeRTOS needs to function correctly.