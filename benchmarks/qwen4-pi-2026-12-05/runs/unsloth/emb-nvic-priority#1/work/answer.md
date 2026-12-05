# USART2 NVIC preemption priority for `xQueueSendFromISR()` (STM32F4, FreeRTOS)

## Allowed values

With `configPRIO_BITS = 4`, the NVIC preemption priority field is 4 bits wide, so values **0–15** are available (lower number = higher actual priority).

Since `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, USART2 **may use any preemption priority from 5 to 15 inclusive**:

```
allowed: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
forbidden: 0, 1, 2, 3, 4   (higher actual priority — NOT allowed)
```

## Why

FreeRTOS's `xQueueSendFromISR()` (and every `FromISR` API) touches kernel data structures (queue lists, ready lists, etc.) and must only ever run when it cannot be interrupted by another kernel-aware context.

- On Cortex-M, FreeRTOS protects its critical sections by raising `BASEPRI` to `configMAX_SYSCALL_INTERRUPT_PRIORITY`:

  ```c
  configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (8 - 4) = 0x50
  ```

- `BASEPRI` masks all interrupts whose priority number is **numerically lower** (i.e. *higher* actual priority) than 0x50 — those are preemption priorities 0–4. Interrupts numbered 5–15 are masked during critical sections.
- Therefore, only ISRs at priority **≥ 5** are guaranteed to be masked while FreeRTOS is in a critical section, making their `FromISR` calls safe.
- An ISR at priority 0–4 could **preempt a FreeRTOS critical section** mid-update. If it then called `xQueueSendFromISR()`, it would corrupt kernel data structures (and the scheduler could be entered at an invalid state). Such high-priority ISRs must never call FreeRTOS API functions — they may only do direct register access / non-kernel work.
- Conversely, the interrupt must not have a priority *worse* than needed, but any value 5–15 is functionally valid for FreeRTOS; note that priorities 5–15 are still free for the user, and values with worse (higher-numbered) priorities are less urgent for real-time response.

## Exact HAL call

The HAL accepts the unshifted priority value (0–15 for a 4-bit field) and shifts it into the 8-bit register itself, and on STM32F4 the preemption priority goes in the second argument (subpriority in the third):

```c
/* USART2 at the highest priority still allowed to call FreeRTOS APIs */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
/* equivalent: any value 5..15 works, e.g. 5 = most urgent allowed */
```

Then enable the interrupt and start the peripheral:

```c
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

If you instead configure priority bits manually, the raw register value corresponds to `0x50` (5 << 4), but `HAL_NVIC_SetPriority()` takes the unshifted `5`.