Done. Wrote `answer.md` in the current folder.

**Summary of the answer:**
- With `configPRIO_BITS = 4`, NVIC priorities run 0–15, but since `xQueueSendFromISR()` touches kernel data, USART2 must be **numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`**, i.e. **priorities 5–15** (0–4 would fire during FreeRTOS critical sections, since only interrupts up to priority 5 are masked — causing races the kernel can't protect against).
- Exact call:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);  // preemption = 5, subpriority = 0
```

The HAL left-shifts by `8 − 4 = 4` bits (register value `0x50`). In practice 5–14 is used since 15 is normally SysTick.