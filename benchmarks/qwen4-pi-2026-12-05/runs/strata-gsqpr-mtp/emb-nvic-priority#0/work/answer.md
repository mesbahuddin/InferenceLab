# USART2 NVIC Priority for FreeRTOS `xQueueSendFromISR()`

## Constraints

- `configPRIO_BITS = 4` → 16 preemption priority levels, NVIC values **0–15**.
- On Cortex-M, a **numerically smaller** NVIC value means a **higher** (more urgent) interrupt.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` means the highest FreeRTOS-aware urgency is priority 5. FreeRTOS masks interrupts up to and including this level inside its critical sections (`portDISABLE_INTERRUPTS` sets BASEPRI to 5), so any interrupt that calls a `...FromISR()` API **must not be more urgent than priority 5**.

## Answer: allowed values 5–15 (in practice 5–14)

`xQueueSendFromISR()` is a FreeRTOS syscall-like API that touches kernel data structures. If an interrupt with priority < 5 (i.e. 0–4) fired while the scheduler was in a critical section, it would preempt the kernel and corrupt FreeRTOS data — FreeRTOS explicitly forbids this and such an interrupt must not call any `FromISR` API.

Therefore USART2 must use a NVIC priority **numerically ≥ 5**:

- **Allowed: 5, 6, 7, … 15**
- **Forbidden: 0, 1, 2, 3, 4** (too urgent; must never call `FromISR` functions)

In practice you would pick **5 through 14**, because priority 15 is the lowest priority and is normally assigned to SysTick (the RTOS tick interrupt, set to `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` = 15). Giving USART2 priority 15 would make it unable to preempt the tick and equal its urgency, so 14 or lower is the sensible range — but anything from 5 up is legal.

A typical choice: **preemption priority 5** (the most urgent FreeRTOS-safe value), with preemption taking precedence over any subpriority.

## Exact HAL call

With `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` (in the STM32Cube HAL/FreeRTOS port these `configLIBRARY_*` values *are* the raw NVIC values, already left-aligned, so you pass 5 directly):

```c
/* Allow FreeRTOS FromISR calls; must be >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);  /* preemption = 5, subpriority = 0 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

(If you want more headroom, any preemption value 5–14 works, e.g. `HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);`.)

## Why not 0–4?

Inside FreeRTOS critical sections the Cortex-M BASEPRI register is set to 5, which blocks only interrupts with urgency worse than 5. An interrupt at priority 0–4 would still fire during those critical sections, potentially preempting kernel list/queue operations mid-update — exactly the race `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` exists to prevent. Such "above FreeRTOS-safe" interrupts must be restricted to pure hardware handling with no FreeRTOS API calls.