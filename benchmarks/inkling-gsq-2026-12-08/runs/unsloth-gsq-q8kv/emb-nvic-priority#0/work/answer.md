# USART2 NVIC preemption priority in FreeRTOS (STM32F4, configPRIO_BITS = 4)

## Short answer

USART2 may use any preemption priority value **0 through 5** (inclusive).
It must **not** use 6–15.

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5);   /* any value 0..5 works; 5 is the usual choice */
```

(0 is the highest priority; 15 is the lowest.)

## Why

With `configPRIO_BITS = 4`, the NVIC has 16 preemption levels (0–15), where **0 is the most urgent** and 15 is least urgent.

On a Cortex-M port of FreeRTOS, interrupts that call FreeRTOS API functions (such as `xQueueSendFromISR()`) are only legal if the interrupt's **preemption priority is numerically ≤ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**. The port implements this by masking, during every critical section, all interrupts with a numerically higher priority value than 5 (via the BASEPRI register). An interrupt at priority 6–15 can therefore be masked mid-critical-section and must never be allowed to touch FreeRTOS internals. An ISR that calls `xQueueSendFromISR()` must be in the set that FreeRTOS leaves unmasked: priorities **0–5**.

So:

- **Allowed:** 0, 1, 2, 3, 4, 5
- **Not allowed:** 6, 7, 8, 9, 10, 11, 12, 13, 14, 15

Notes:

- `xQueueSendFromISR()` is the right API to call from this ISR (it is safe and is exactly the FromISR path). Do **not** call the blocking `xQueueSend()` from the ISR.
- Using 0 is legal but makes USART2 the absolute top-priority interrupt; 5 (the ceiling FreeRTOS allows) is the conventional choice and leaves the scheduler, other handlers, and critical-section unmasking intact.
- `HAL_NVIC_SetPriority()` sets the NVIC **preemption** priority (0–15, 0 = highest) for the given IRQ; the FreeRTOS rule above is about preemption priority, which is the only priority level the Cortex-M FreeRTOS port masks via BASEPRI. Do not rely on the subpriority field for this.
- Remember that setting the priority does not enable the interrupt — pair it with the usual `HAL_NVIC_EnableIRQ(USART2_IRQn)` / NVIC enable that the port already uses.
