Done. Answer written to `answer.md`.

**Summary:** With `configPRIO_BITS = 4` on STM32F4, USART2 may use preemption priorities **5–15** (NVIC register values 0x50–0xF0), because any interrupt numerically below 5 (0–4) is more privileged than `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` and cannot be masked by the kernel's critical sections — calling `xQueueSendFromISR()` from there is unsafe. The exact call:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```

(HAL takes the preemption priority unshifted; subpriority 0–15 is free since it doesn't affect FreeRTOS safety.)