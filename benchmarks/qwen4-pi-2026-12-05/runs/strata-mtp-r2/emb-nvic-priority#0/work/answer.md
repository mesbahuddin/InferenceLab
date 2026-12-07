# USART2 NVIC priority for calling `xQueueSendFromISR()`

## Allowed values

With `configPRIO_BITS = 4` and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`:

- **Allowed preemption priority values: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15**
- **Forbidden: 0–4**

## Why

- On Cortex-M, a **numerically smaller** NVIC value means a **higher** (more urgent) priority. So 0 is the most urgent and 15 is the least urgent.
- FreeRTOS rules:
  - Interrupts with a **higher priority (numerically lower) than `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`** (i.e., priorities 0–4 here) are "above" the kernel's critical-section masking level. They are **never masked** by FreeRTOS, so calling any `FromISR` API from them would race with the kernel — FreeRTOS asserts/fails.
  - Interrupts at `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` **or numerically higher (lower urgency)** — i.e., **5–15** — *are* masked by FreeRTOS while it is in a critical section, and are therefore allowed to call `xQueueSendFromISR()` and the other `FromISR` APIs.
- Since USART2 calls `xQueueSendFromISR()`, its preemption priority must be **≥ 5** (numerically), i.e., in the range **5–15**. Priorities 0–4 are reserved for time-critical interrupts that never use FreeRTOS APIs.

## The HAL call

`HAL_NVIC_SetPriority()` takes the **raw** NVIC register value (already shifted into the high bits), so the library priority must be left-aligned: with 4 implemented priority bits, `5` becomes `5 << 4 = 0x50 (80)`.

```c
/* Library priority 5 (the safest/lowest-urgency syscall level), subpriority 0 */
HAL_NVIC_SetPriority(USART2_IRQn, 5 * (1 << (8 - configPRIO_BITS)), 0);
/* Equivalent explicit form: */
/* HAL_NVIC_SetPriority(USART2_IRQn, 0x50, 0);  <-- 80 = 5 << 4 */

/* Then enable the interrupt */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Using exactly priority 5 (the `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` level) is the usual convention: it is the least-urgent level that is still kernel-safe, minimizing the chance of blocking more urgent work. Any value in 5–15 is permissible; values 0–4 are not, because `xQueueSendFromISR()` may only be called from interrupts that FreeRTOS can mask.

(Also required for correctness: ` NVIC_PRIORITYGROUP` set so 4 bits are preemption and 4 bits are sub — consistent with `configPRIO_BITS = 4` — which `HAL_NVIC_SetPriority(USART2_IRQn, 0x50, 0)` assumes.)
