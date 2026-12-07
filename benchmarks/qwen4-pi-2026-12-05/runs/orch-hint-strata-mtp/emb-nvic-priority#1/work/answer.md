# USART2 priority for `xQueueSendFromISR()` on STM32F4 + FreeRTOS

## Allowed values

With `configPRIO_BITS = 4` and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, any interrupt that
calls a `FromISR` API **may only use preemption priority 5, 6, 7, ... 15** (numerically greater than or
equal to 5).

**Forbidden: 0, 1, 2, 3, 4** — numerically lower (i.e. more urgent) than the maximum-syscall priority.

## Why

- On Cortex-M, the NVIC priority number is *inverted*: **lower number = higher urgency**. Priority 0
  preempts everything; priority 15 is the least urgent.
- FreeRTOS protects its critical sections by raising **BASEPRI** to
  `configMAX_SYSCALL_INTERRUPT_PRIORITY`, masking all interrupts with *numerically ≥* priority values
  (i.e. priorities 5–15, equally or less urgent). Interrupts with numerically lower values
  (priorities 0–4, more urgent) are **not** masked and keep running even inside critical sections,
  which is exactly why only 5–15 can safely call `FromISR` APIs (the kernel can block them during
  critical sections) and 0–4 cannot.
- Compute the shifted value from the given config:

```c
/* configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (8 - 4) = 0x50 (80) */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( 5 << (8 - configPRIO_BITS) )  /* 5 << 4 = 0x50 */
```

- If an interrupt more urgent than BASEPRI (priority 0–4) calls `xQueueSendFromISR()`, it could run
  *inside* a FreeRTOS critical section (BASEPRI cannot mask it), corrupting kernel data structures.
  The kernel detects this in `vPortValidateInterruptPriority()` (called from `xQueueGenericSend`
  and friends), which fires `configASSERT` — typically a hard fault / assertion loop — because
  `ulInterruptPriorityNumber < uxAllowedPriority`.
- **NVIC priority grouping:** FreeRTOS requires *all 4 implemented bits as preemption priority and
  zero bits for subpriority*, i.e. grouping 4 (`NVIC_PRIORITYGROUP_4`), usually set once via
  `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`. Then the preemption field is the full nibble
  and the 4-bit value 5 maps directly to the shifted register value `0x50` expected by BASEPRI.
  (The STM32CubeMX FreeRTOS config normally does this for you.)

## Exact calls

Choose priority 5 (the most urgent legal value — leaves 6–15 free for other ISRs):

```c
/* Once at startup (all 4 bits preemption, 0 subpriority): */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

/* USART2: */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption = 5, subpriority = 0 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

`HAL_NVIC_SetPriority()` shifts the 4-bit value left by `(8 - configPRIO_BITS)` = 4, writing
`0x50` into the NVIC register — exactly the BASEPRI threshold, so USART2 sits at the boundary where
`FromISR` calls are safe: priority 5 is the most urgent priority that is still masked by BASEPRI.

> Rule of thumb: interrupts that touch FreeRTOS APIs must be **numerically ≥ 5**; only pure,
> FreeRTOS-independent ISRs (e.g. hard real-time control loops) may use 0–4.