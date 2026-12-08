Done. Answer written to `answer.md`.

Summary: USART2 may use preemption priorities **5–15** (numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`), since `xQueueSendFromISR()` requires the interrupt to stay at or below the kernel's protection threshold; 0–4 are forbidden. The exact call is:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   // encoded as raw 0x50 with configPRIO_BITS = 4
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

with the handler using `xQueueSendFromISR()` plus `portYIELD_FROM_ISR()`.