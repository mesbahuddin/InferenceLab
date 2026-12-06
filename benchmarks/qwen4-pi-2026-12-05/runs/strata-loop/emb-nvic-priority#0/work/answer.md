# USART2 NVIC preemption priority with FreeRTOS on STM32F4

## Answer

USART2's interrupt handler calls `xQueueSendFromISR()`, so it **may only use preemption priority values 5 through 15** (numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`).

## Why

- On the STM32 Cortex-M NVIC, a **numerically lower** priority value means a **higher** actual interrupt priority. So value 0 is the most aggressive interrupt and 15 is the least.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` defines the *highest* (numerically lowest) interrupt priority from which FreeRTOS "FromISR" APIs may be called. With `configPRIO_BITS = 4`, the kernel scales this library-level value into the 4-bit NVIC register value (5 on the F4, since all 4 bits are implemented).
- FreeRTOS critical sections mask interrupts at priority 5 and above (numerically ≥ 5) using `BASEPRI`. If an interrupt runs at a numerically **lower** value (0–4), it is **not masked** by the kernel, so it could preempt FreeRTOS data-structure updates and corrupt them. Therefore any ISR calling `xQueueSendFromISR()` (or any `...FromISR` API) must run at a priority numerically **equal to or greater than 5**.
- Result: allowed preemption priorities are **5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15**. Priorities 0–4 are reserved for interrupts that never touch the FreeRTOS kernel.

## Exact HAL call

Setting USART2 to preemption priority 6 (any value in 5–15 is legal; 6 is a common choice), with subpriority 0:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
//                     ^USART2 IRQ  ^preemption  ^subpriority (0-15 with 4 bits on F4)
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Notes:

- The second argument must satisfy `>= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. ≥ 5).
- Also ensure `configMAX_SYSCALL_INTERRUPT_PRIORITY` and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` in `FreeRTOSConfig.h` are consistent, and call `HAL_NVIC_SetPriorityGrouping()` so preemption bits occupy the expected positions (e.g. `NVIC_PRIORITYGROUP_4` gives all 4 bits to preemption).