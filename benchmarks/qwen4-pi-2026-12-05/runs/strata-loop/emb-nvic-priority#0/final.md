Done. Wrote the answer to `answer.md`:

- **Allowed priorities: 5–15.** Because the NVIC treats lower numbers as higher priority, and FreeRTOS only masks interrupts at `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5) and numerically greater, an ISR calling `xQueueSendFromISR()` must not run at 0–4 (those can't be masked by `BASEPRI` and would corrupt kernel data).
- **HAL call:** `HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);` (any preemption value ≥ 5 is legal).