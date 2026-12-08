Answer written to `answer.md`.

**Summary:**

- **Allowed NVIC preemption priorities: 5–15** (numerically ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`). **0–4 are forbidden.**
- **Why:** Cortex‑M priority numbers are inverted (0 = highest). FreeRTOS protects kernel data with `BASEPRI = 5 << (8-4) = 0x50`, which masks only IRQs 0–4. An ISR at priority 0–4 can preempt a kernel critical section mid‑update and corrupt queues/ready lists — which is what the `configASSERT(ucCurrentPriority >= ucMaxSysCallPriority)` in `port.c` catches. Since `configPRIO_BITS (4) == __NVIC_PRIO_BITS (4)`, no manual bit shifting is needed; the HAL shifts into bits[7:4] itself.

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4); /* all 4 bits preemption */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```