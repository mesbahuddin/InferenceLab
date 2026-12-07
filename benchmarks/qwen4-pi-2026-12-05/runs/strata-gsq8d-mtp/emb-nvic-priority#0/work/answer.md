# USART2 NVIC priority for calling `xQueueSendFromISR()` (FreeRTOS on Cortex-M4)

## Setup

- `configPRIO_BITS = 4` → the NVIC uses 4 priority bits, so preemption priority values range **0–15**.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`.
- USART2's ISR calls `xQueueSendFromISR()`, which is a FreeRTOS "FromISR" API that touches kernel data structures.

## Which priorities are allowed

**USART2 may use preemption priorities 5–15** (numerically ≥ 5). Values 0–4 are forbidden.

### Why

On Cortex-M, **a lower numeric priority value means higher interrupt urgency**. FreeRTOS critical sections disable interrupts *up to and including* `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`. Therefore:

- If USART2 had priority **0–4** (more urgent than the threshold), its ISR would **not** be masked by FreeRTOS critical sections. The kernel could be in the middle of updating a queue (or another shared structure) when the ISR fires, causing data corruption / race conditions. FreeRTOS explicitly forbids calling any `FromISR` API from an interrupt more urgent than the threshold — this is checked by `configASSERT`.
- With priority **≥ 5**, the USART2 interrupt is always blocked while the kernel is in a critical section, so `xQueueSendFromISR()` is safe.

Note: priority 15 is the value normally assigned to **SysTick** (`configLIBRARY_LOWEST_INTERRUPT_PRIORITY`), and 0 is often reserved for time-critical hardware. So in practice USART2 is typically given something like **5–14**; anything in 5–15 is technically legal as long as no two interrupts that must preempt each other collide.

## Exact call

The HAL shifts the 4-bit priority value into the top bits of the 8-bit register (shift left by `8 - configPRIO_BITS = 4`), so you pass the plain priority number:

```c
// configPRIO_BITS = 4, max syscall priority = 5
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);  // preemption = 5, subpriority = 0
```

This corresponds to NVIC register value `5 << 4 = 0x50`. Any value 5–15 works; `5` is the conventional choice (most urgent interrupt still safe for FreeRTOS). Enable it with `HAL_NVIC_EnableIRQ(USART2_IRQn);`.