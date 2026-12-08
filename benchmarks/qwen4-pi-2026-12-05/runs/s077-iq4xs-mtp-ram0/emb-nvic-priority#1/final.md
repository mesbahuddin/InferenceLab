Done. Wrote `answer.md` (182 lines, 3 fenced C blocks).

**Summary of the answer:**

- **16 levels (0–15)** since `configPRIO_BITS = 4`; Cortex-M is inverted, so **0 = most urgent**.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is the *numerically lowest (highest-urgency)* level allowed to call a `...FromISR()` API — the kernel raises `BASEPRI` to it, masking everything numerically below.
- Therefore **USART2 may use 5–15**; **0–4 are illegal** (they run during kernel critical sections and would corrupt FreeRTOS lists/queues).
- Recommended call, with grouping set so all 4 bits are preemption bits:

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption 5, sub 0 */
```

The file also covers the common traps: pass the *un-shifted* library value to HAL (HAL does the `<< (8 - configPRIO_BITS)` shift), why grouping ≠ 4 breaks the ordering assumption, SysTick at 15, `configASSERT` in debug builds to catch violations, plus a complete `USART2_IRQHandler` with `portYIELD_FROM_ISR()` and the 3-bit-grouping alternative.