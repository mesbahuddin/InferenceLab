Answer written to `answer.md`. Summary:

- **Allowed:** preemption priorities **0–4** (strictly lower than `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`; FreeRTOS masks interrupts with numeric priority ≥ 5 via `BASEPRI`, so a handler calling `xQueueSendFromISR()` there is not allowed).
- **Not allowed:** 5–15 (and configPRIO_BITS=4 gives 16 levels max anyway).
- **Call:** `HAL_NVIC_SetPriority(USART2_IRQn, 4);` (16-bit logical value; HAL shifts by `8 - 4 = 4` internally, writing `0x40`), with 0–4 all valid.