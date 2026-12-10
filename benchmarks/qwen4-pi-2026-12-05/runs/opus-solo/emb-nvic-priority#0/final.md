I wrote the answer to `answer.md`. USART2 can use any preemption priority from 5 to 15. It must not use 0–4, because it calls `xQueueSendFromISR()`.

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Priority 5 is the most urgent value allowed. Anything from 6 to 15 also works.

**Why:**
- **Lower number means more urgent.** With 4 priority bits, the chip has levels 0 to 15.
- **Critical sections only block 5–15.** When FreeRTOS enters a critical section, it sets the interrupt mask register (BASEPRI) to `5 << 4 = 0x50`. That holds back priorities 5–15 but lets 0–4 keep running.
- **0–4 can interrupt the kernel mid-update.** If an ISR at 0–4 calls a FreeRTOS function, it can change the kernel's queues and lists at the same moment and corrupt them.
- **The grouping must be all preemption.** `NVIC_PRIORITYGROUP_4` puts all 4 bits into preemption priority. If `configASSERT()` is defined, FreeRTOS checks both the priority and this grouping at runtime and stops if either is wrong.

The file also includes a short example of the USART2 interrupt handler using `xQueueSendFromISR()` and `portYIELD_FROM_ISR()`.