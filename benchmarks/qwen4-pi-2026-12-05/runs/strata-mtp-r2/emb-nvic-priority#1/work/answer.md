# USART2 NVIC priority with FreeRTOS (configPRIO_BITS = 4, max syscall priority = 5)

## Which values are allowed?

**Numeric NVIC priority values 5 through 15** are permitted for USART2; values **0–4 are not**.

## Why?

- With `configPRIO_BITS = 4`, the NVIC priority field is 4 bits wide, giving 16 levels: **0–15**.
- On Cortex-M, a **numerically lower** value means a **higher** actual interrupt priority (priority 0 is the most aggressive).
- FreeRTOS kernel objects must only be touched from interrupt service routines that **cannot preempt a critical section**. `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` defines the highest-priority (numerically lowest) interrupt level that is allowed to call FreeRTOS "FromISR" APIs such as `xQueueSendFromISR()`.
- Any interrupt with a numerically lower priority value than 5 (i.e., 0–4) runs at a priority level FreeRTOS considers "too high" — it could preempt FreeRTOS critical sections and corrupt kernel data structures. Therefore those levels are off-limits.
- Since USART2's handler calls `xQueueSendFromISR()`, it must be programmed at priority **5 or numerically greater** — i.e., **5, 6, …, 15**. Priority 5 is the safest/most conventional choice (the highest priority still safe for kernel calls).

## Exact HAL call

```c
/* USART2 interrupt: must be at or below (numerically >=) the
 * FreeRTOS max syscall interrupt priority (5) */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

Notes on this call:

- The second argument is the **preemption priority** (5); the third is the **subpriority** (0). Subpriority does not affect FreeRTOS safety since the library only checks the preemption priority grouping.
- The CMSIS `NVIC_SetPriority()` shifts the 4-bit value into the implemented bits (`5 << 4 = 0x50` on STM32F4, where only the top 4 bits of the priority byte are implemented).
- Before enabling the interrupt, the priority grouping must give all 4 bits to preemption priority, e.g. `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);` — and FreeRTOS expects the same grouping (typically configured via `configMAX_SYSCALL_INTERRUPT_PRIORITY` / `vPortValidateInterruptPriority` checks).

Equivalently, if the interrupt was already enabled, `NVIC_SetPriority(USART2_IRQn, 5 << (8 - __NVIC_PRIO_BITS));` (i.e., raw `0x50`) achieves the same result.