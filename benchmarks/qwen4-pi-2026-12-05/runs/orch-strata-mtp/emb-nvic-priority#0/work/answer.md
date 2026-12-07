# USART2 NVIC priority for FreeRTOS `xQueueSendFromISR()`

## Answer

USART2 may use preemption priorities **5 through 15** (numerically >= 5). Values **0-4 are forbidden** for any ISR that calls a FreeRTOS "FromISR" API.

## Why

On Cortex-M, a **numerically lower** NVIC value means **higher urgency**. With `configPRIO_BITS = 4`:

```
configMAX_SYSCALL_INTERRUPT_PRIORITY = configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)
                                     = 5 << 4 = 0x50
```

FreeRTOS enters critical sections by writing `0x50` to **BASEPRI**, which masks only interrupts with priority 5..15 (register values `0x50..0xF0`). Interrupts at 0..4 are **never masked** by the kernel, so they could preempt the kernel mid-update of the queue/ready lists and corrupt its data structures; hence they must not call any FreeRTOS API. With `configASSERT()` defined, `vPortValidateInterruptPriority()` (called inside `xQueueSendFromISR`) will assert if the ISR's priority is 0..4. Do **not** leave USART2 at the default priority 0 — that is a common bug.

## Priority grouping

FreeRTOS on Cortex-M requires all priority bits to be preemption bits: `NVIC_PRIORITYGROUP_4` (`HAL_Init()` sets this by default; set it explicitly if unsure), so the subpriority must be 0.

## Code

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);   /* done by HAL_Init(); all 4 bits = preemption */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);              /* preempt prio 6 (allowed range 5..15), subprio 0 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Note: **5 is also legal** (the highest-urgency allowed); 6 is chosen to leave 5 for something more urgent, and any value 5..15 works. The raw `HAL_NVIC_SetPriority()` argument is the 0-15 number, **not** the shifted `0x50` value.

## ISR example

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint8_t byte;

    if (USART2->SR & USART_SR_RXNE) {
        byte = (uint8_t)(USART2->DR);
        xQueueSendFromISR(xRxQueue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```