Done. Answer written to `answer.md`.

**Summary of the answer:**

- **Allowed values:** USART2 may use NVIC preemption priorities **5–15** (numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`). Priorities 0–4 are forbidden for any interrupt calling FreeRTOS APIs.
- **Why:** FreeRTOS masks only interrupts numerically below 5 (logically higher priority) in its critical sections. An interrupt at priority 0–4 could fire mid-critical-section, corrupting kernel data structures. Since Cortex-M uses smaller numbers for higher logical priority, FromISR calls require "low" (numerically ≥ 5) interrupts.
- **Exact call:** `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` — no shifting needed since `configPRIO_BITS = 4` equals the STM32F4's `__NVIC_PRIO_BITS = 4`, so the HAL passes the value through unchanged.