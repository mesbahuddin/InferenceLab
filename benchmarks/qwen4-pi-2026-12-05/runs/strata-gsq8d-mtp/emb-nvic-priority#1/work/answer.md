# USART2 NVIC Preemption Priority for FreeRTOS Syscall use

## Setup

- `configPRIO_BITS = 4` → 4 bits of preemption priority → 16 possible values (0–15), where **0 is the highest (most aggressive) priority and 15 is the lowest**.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` → FreeRTOS guarantees that interrupts with a preemption priority **numerically ≥ 5** (i.e. priority 5 through 15) are masked while the kernel is in a critical section.

## Answer: which values may USART2 use?

USART2 may use preemption priorities **5, 6, 7, 8, 9, 10, 11, 12, 13, 14, or 15**.

## Why?

`xQueueSendFromISR()` is an "FromISR" kernel API call. The kernel only protects its data structures (queues, ready lists, etc.) by temporarily raising the BASEPRI to the level of `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`. This masks only interrupts whose priority is numerically **greater than or equal to 5** (lower/equal urgency).

- If USART2 had a priority **0–4** (numerically lower = more aggressive), its ISR would fire *even while the kernel is inside a critical section*, corrupting FreeRTOS data structures — the kernel cannot mask it. FreeRTOS asserts / fails in this case.
- If USART2 has a priority **≥ 5**, the kernel can mask it during critical sections, so calling `xQueueSendFromISR()` (and any other `...FromISR` API) is safe.

Note: on STM32 the NVIC has two fields — preemption priority and subpriority. Only the **preemption** part is compared against BASEPRI; the subpriority does not affect interrupt masking, so subpriority can be chosen freely (0 is typical, since a lower subpriority number preempts a higher one among equal preemption levels).

## Exact HAL call

```c
/* configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
//                     ^IRQn      ^preemption  ^subpriority
// Preemption 5 is the highest-urgency (lowest-number) priority safe for
// calling xQueueSendFromISR(); any value 5..15 is equally legal.

HAL_NVIC_EnableIRQ(USART2_IRQn);
```

The ISR then looks like:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* handle received byte */
    if (/* RXNE interrupt and data ready */) {
        uint8_t byte = USART2->DR;
        xQueueSendFromISR(xMyQueue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Choosing preemption priority **5** (the least-negative case, most aggressive safe value) gives USART2 the earliest response among syscall-capable interrupts; pick a higher number (6–15) only if you want other, more urgent interrupts to preempt it.