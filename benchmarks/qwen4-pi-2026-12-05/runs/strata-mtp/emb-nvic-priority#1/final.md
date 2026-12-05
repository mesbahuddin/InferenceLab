Done. Wrote `answer.md` with the solution:

**Answer summary:** USART2 may use NVIC preemption priorities **5–15**. Since smaller numbers mean higher urgency on Cortex-M, and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is the most urgent level allowed to call FreeRTOS "FromISR" APIs, USART2 must be numerically ≥ 5 so FreeRTOS can mask it during kernel critical sections. Priorities 0–4 must never call such APIs.

**Exact call** (with NVIC priority group 4):
```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
```
with subpriority 0 (no nested RTOS ISRs of equal preemption level).