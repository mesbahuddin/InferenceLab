Done. Answer written to `answer.md`:

- **Allowed values:** preemption priorities **5–15** (0–4 forbidden)
- **Why:** On Cortex-M, lower numbers = higher urgency. Only interrupts at or below `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5) are masked by FreeRTOS critical sections, so only they may safely call `FromISR` APIs like `xQueueSendFromISR()`.
- **HAL call:** `HAL_NVIC_SetPriority(USART2_IRQn, 5 << 4, 0)` → `HAL_NVIC_SetPriority(USART2_IRQn, 0x50, 0)`, since the HAL takes the raw left-aligned NVIC value (4 priority bits).