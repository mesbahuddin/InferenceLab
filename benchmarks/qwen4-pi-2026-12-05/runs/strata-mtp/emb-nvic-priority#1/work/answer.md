# USART2 NVIC priority for FreeRTOS ISR usage (STM32F4, Cortex-M4)

## Which values are allowed: 5 through 15

USART2's interrupt handler calls `xQueueSendFromISR()`, which is an "FromISR" FreeRTOS API that touches kernel data structures. On Cortex-M, any interrupt that may call such APIs **must have a preemption priority that is numerically greater than or equal to** `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (here, 5).

Why:

- On Cortex-M, a **smaller** priority number means a **higher** (more urgent) interrupt. Priority 0 is the most urgent.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` defines the most urgent interrupt level allowed to call FreeRTOS "FromISR" APIs.
- FreeRTOS uses this critical-priority mechanism to mask all interrupts that are at or above this urgency when it enters its critical sections (e.g., while modifying a queue). If an ISR more urgent than this level (priority 0–4) fired in the middle of a kernel critical section, it could corrupt kernel data structures, since FreeRTOS cannot mask those higher-urgency interrupts.
- Therefore USART2 must be at priority **5, 6, 7, 8, 9, 10, 11, 12, 13, 14, or 15** — i.e., numerically ≥ 5, so FreeRTOS can always mask it during critical sections.
- With `configPRIO_BITS = 4`, there are 16 implemented priority levels (0–15) for preemption and subpriority, so the full 5–15 range is valid.

Allowed preemption priority values: **5–15**. (Priority 0–4 must be reserved for interrupts that never call FreeRTOS API functions.)

## Exact HAL call

Using NVIC priority group 4 (all 4 bits for preemption priority, 0 bits for subpriority — the typical FreeRTOS configuration on STM32, set via `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`):

```c
/* USART2: preemption priority 5 (at the FreeRTOS syscall limit), subpriority 0.
 * Must be called after HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);
 * with group 4 the second argument carries the preemption priority. */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

Notes:

- Any preemption value 5–15 works (e.g., `HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);`); 5 is the most urgent value still allowed to call `xQueueSendFromISR()`.
- The subpriority argument is 0 because FreeRTOS requires that interrupts of equal preemption priority not preempt each other (no nested RTOS ISRs). If a different NVIC priority grouping is used, the preemption bits given to `HAL_NVIC_SetPriority` must still map to a value ≥ 5, and the subpriority must still be 0 for RTOS calls.
- The corresponding `FreeRTOSConfig.h` settings assumed: `configPRIO_BITS = 4`, `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`.