# NVIC preemption priority for USART2 (FreeRTOS, configPRIO_BITS = 4)

## Which values are allowed

`USART2` calls `xQueueSendFromISR()`, so it **is a FreeRTOS-aware interrupt**. With
`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, USART2 may use any preemption
priority value from **5 to 15** (inclusive). Values **0–4 are forbidden** for this
interrupt.

## Why

- On Cortex-M (STM32F4), a **lower numeric priority value means a higher/more urgent
  interrupt**. Priority 0 is the highest urgency, 15 is the lowest.
- FreeRTOS masks interrupts at priority 5 and below-urgency levels inside its critical
  sections (when it suspends the scheduler / manipulates kernel data structures).
  Any interrupt whose NVIC priority is numerically **less than 5** (i.e. priorities
  0–4, more urgent than the mask level) **cannot be masked** by FreeRTOS.
- If such an interrupt fired during a kernel critical section and called a
  FromISR API function, it could corrupt FreeRTOS data structures — so this is not
  allowed. `configASSERT()` inside the kernel enforces this: a FromISR call from an
  interrupt with priority numerically below 5 triggers an assertion failure.
- Therefore, interrupts that call FreeRTOS APIs (like `xQueueSendFromISR()`) must sit
  at a NVIC priority **numerically greater than or equal to 5**, i.e. **5…15**, and
  priorities 0–4 must be reserved for interrupts that never touch the FreeRTOS API.

Note on grouping: FreeRTOS on Cortex-M requires `NVIC_PRIORITYGROUP_4` (4 bits of
preemption priority, 0 bits of subpriority), because `configPRIO_BITS = 4`. The
`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` value is compared against the
preemption priority.

## Exact HAL call

Choosing priority 6 (safely within the allowed 5–15 range, leaving headroom for other
FreeRTOS-aware interrupts) with subpriority 0 (required when using 4 priority bits):

```c
/* FreeRTOS-aware interrupt: priority must be >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (5) */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

(`HAL_NVIC_SetPriority(USART2_IRQn, 5, 0)` would also be valid — 5 is the boundary
value and is allowed — but a slightly higher number like 6 keeps priority 5 free for
other uses. Priority grouping should be set to 4 bits of preemption, 0 bits of
subpriority, e.g. `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);` typically done
by FreeRTOS's `vPortSetupInterruptController()`.)