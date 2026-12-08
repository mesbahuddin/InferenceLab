# USART2 NVIC priority with FreeRTOS (configPRIO_BITS = 4, MAX_SYSCALL = 5)

## Allowed priority values

USART2 may use **preemption priority values 5 through 15** (i.e. 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15).

It may **not** use 0, 1, 2, 3, or 4.

## Why

- `configPRIO_BITS = 4` means the Cortex-M NVIC priority register carries **4 implemented bits**, giving 2^4 = **16 levels: 0-15**.
- In ARM Cortex-M, a **numerically smaller** priority value means a **higher urgency** (it preempts more aggressively). 0 is the most urgent, 15 the least.
- FreeRTOS uses `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (= 5) to define the *most urgent* priority an interrupt is allowed to have while still calling a FreeRTOS `...FromISR()` API (`xQueueSendFromISR`, `xSemaphoreGiveFromISR`, etc.).
- The critical section inside the kernel is protected by **raising the base priority mask** to the level of `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5). Any interrupt with a priority **numerically lower** than 5 (i.e. 0-4) is *higher urgency* than that mask, so it would still fire and preempt the kernel mid-operation, corrupting FreeRTOS data structures.
- Therefore only interrupts whose priority is **numerically >= 5** are guaranteed to be masked during kernel critical sections and are safe to call FreeRTOS APIs. Those are priorities **5, 6, ... 15**.

Because USART2 calls `xQueueSendFromISR()`, it must be assigned one of those safe values. The minimum (highest-urgency) legal value is **5**.

## The exact call

With `configPRIO_BITS = 4`, FreeRTOS configures the NVIC priority grouping so all 4 bits are preemption bits and the subpriority is 0. Assign USART2 the most urgent *allowed* priority (5):

```c
/* IRQn for USART2 on STM32F4; preemption = 5, subpriority = 0 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

Notes:
- The 2nd argument is the **preemption priority** (5 = `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`); the 3rd is the **subpriority** (0 here, since all 4 bits go to preemption).
- Any value from 5 to 15 is safe; 5 is chosen as the highest-urgency option that is still permitted to call the FreeRTOS API.