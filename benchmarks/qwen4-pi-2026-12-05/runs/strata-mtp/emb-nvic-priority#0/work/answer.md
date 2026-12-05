# USART2 NVIC priority with FreeRTOS on STM32F4

## Setup

- STM32F4: 4 implementation-defined NVIC priority bits (`__NVIC_PRIO_BITS = 4`), matching FreeRTOS `configPRIO_BITS = 4`.
- Cortex-M4 NVIC priorities are stored in the **upper 4 bits** of the 8-bit priority register; the low 4 bits read as zero.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` means the highest FreeRTOS-safe (most privileged) interrupt is priority **5**. In NVIC-register terms, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << 4 = 0x50`.

## Which values may USART2 use?

`xQueueSendFromISR()` is a "FromISR" API call, so USART2 **must not run at a numerically lower priority than 5** (i.e., must not be more privileged). Anything above FreeRTOS's threshold (priorities 0–4) is not reachable by the kernel's critical sections / `portMAX_DELAY` masking, so calling a `...FromISR()` function from there would corrupt kernel state.

Therefore USART2 may use **preemption priorities 5 through 15** (numerically ≥ 5, meaning logically ≤ FreeRTOS's most-privileged safe interrupt). Because the STM32F4 only implements the top 4 bits, each preemption priority maps to a distinct register value:

| Preemption priority | NVIC register value |
|---|---|
| 5  | 0x50 |
| 6  | 0x60 |
| 7  | 0x70 |
| ... | ... |
| 15 | 0xF0 |

Any of 5, 6, 7, …, 15 is valid. Priorities 0–4 are **forbidden** for USART2 if its ISR calls `xQueueSendFromISR()`. The subpriority (within the same preemption level) may be anything 0–15; it does not affect FreeRTOS safety, only tie-breaking between equal-priority interrupts.

In practice you pick the *least privileged* value that still meets the UART's latency needs — 5 is the most urgent legal choice.

## Exact HAL call

STM32 HAL's `HAL_NVIC_SetPriority()` takes the preemption priority unshifted (HAL shifts it left internally by `4 - __NVIC_PRIO_BITS`), so:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption priority 5, subpriority 0 */
NVIC_EnableIRQ(USART2_IRQn);
```

This places USART2 at the highest FreeRTOS-safe priority: it can safely call `xQueueSendFromISR()` (and `FromISR` APIs up to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`), while priorities 0–4 remain reserved for time-critical handlers that never touch the FreeRTOS kernel.