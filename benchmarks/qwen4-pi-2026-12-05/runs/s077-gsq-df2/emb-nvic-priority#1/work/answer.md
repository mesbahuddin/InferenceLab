# NVIC preemption priority for USART2 with FreeRTOS (STM32F4)

## Allowed values

`xQueueSendFromISR()` is a FreeRTOS "FromISR" API, so the USART2 interrupt **must not have a higher preemption priority (numerically lower NVIC value) than the maximum syscall interrupt priority**. Otherwise it could preempt a critical section inside the kernel and corrupt FreeRTOS data structures.

With `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, only interrupts whose NVIC preemption priority is **numerically ≥ 5** may call FreeRTOS APIs. With `configPRIO_BITS = 4` the preemption field holds values 0–15, so USART2 may use:

**5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15**

Values **0–4 are forbidden**: an interrupt numbered 0–4 has higher urgency than the kernel's protection threshold and could interrupt FreeRTOS critical sections.

- Value **5** is the *highest* (most urgent) priority a FreeRTOS API-calling interrupt may use — it is allowed.
- Values **0–4** are reserved for time-/priority-critical interrupts that never touch FreeRTOS APIs.
- On the STM32, a numerically *larger* value means *lower* urgency, so 15 is the least urgent.

## The HAL call

The STM32F4 has 4 priority bits, so the priority register is left-aligned: the HAL (when `configPRIO_BITS = 4` is visible to it) shifts the logical preemption/subpriority values left by `4` bits. You pass the logical values, not the raw register value:

```c
/* Logical preemption priority 5, subpriority 0.
 * HAL encodes this as raw NVIC priority 5 << 4 = 0x50. */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

The handler must use the `FromISR` variant and yield if a higher-priority task was woken:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* ... read data from USART2 ... */
    xQueueSendFromISR(xMyQueue, &byte, &xHigherPriorityTaskWoken);

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Why 5 and not something else

- Any value in 5–15 is safe, but 5 gives USART2 the greatest allowed responsiveness. Choose a value ≥ 5 based on your system's urgency ordering; what matters is that no API-calling interrupt is numbered below 5.
- The exact register write is `0x50` (= 5 << 4) because only the top 4 bits of the 8-bit priority field are implemented; the HAL's `NVIC_PRIORITY_SUB`/shift macros handle this, but the FreeRTOS `FreeRTOSConfig.h` must match:

```c
#define configPRIO_BITS                                4
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY        15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY   5
```