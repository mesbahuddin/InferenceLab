Done. Answer written to `answer.md`:

- **Allowed priorities: 5–15** (numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`). Priorities 0–4 are too urgent to call FreeRTOS `FromISR()` APIs, since FreeRTOS masks interrupts below (numerically) that level inside critical sections, so ISRs at 0–4 could corrupt kernel data.
- **HAL call:** `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` followed by `NVIC_EnableIRQ(USART2_IRQn);` — any preemption value 5–15 is valid (e.g. 10 for less urgency), passed unscaled as HAL expects.

The file also includes a note on the scaling pitfall and a sample ISR using `xQueueSendFromISR()` + `portYIELD_FROM_ISR()`.