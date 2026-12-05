# USART2 NVIC preemption priority for a FreeRTOS STM32F4 project

## Allowed values: 0–4

With `configPRIO_BITS = 4`, the Cortex-M4 NVIC provides 16 preemption priority levels (0 = highest … 15 = lowest). A handler that calls a FreeRTOS API from an interrupt (here `xQueueSendFromISR()`) must run **strictly higher (numerically lower) than `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**.

With `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, FreeRTOS masks interrupts whose numeric preemption priority is **greater than or equal to 5** (via `BASEPRI`), because those levels may not be safely used to call FreeRTOS API functions from an ISR. Therefore USART2 may only use:

**0, 1, 2, 3, 4**

Values 5–15 (including 5 itself) are **not permitted** — the handler would be masked and its `xQueueSendFromISR()` call would be unreliable/illegal.

Note: configPRIO_BITS = 4 also means only 16 levels exist; HAL takes the logical (0–15) priority and scales it into the 4-bit hardware field (bit shift of `8 - configPRIO_BITS` = 4) internally.

## Recommended call

Use the lowest numeric priority that is still strictly above the threshold — 4 — so USART2 can be preempted by genuinely more urgent interrupts at levels 0–3, while still being safely unmasked:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 4);
```

This writes the preemption field `(4 << (8 - 4)) = 0x40` into the USART2 interrupt priority register. Any value in 0–4 is valid; pick the one matching the system's priority scheme (e.g. `HAL_NVIC_SetPriority(USART2_IRQn, 0);` if USART2 must be the most urgent interrupt). Do not use 5 or higher.
