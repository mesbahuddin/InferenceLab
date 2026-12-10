# USART2 NVIC priority with FreeRTOS (STM32F4)

## Short answer

USART2 can use any **preemption priority from 5 to 15**, meaning any value **numerically greater than or equal to**
`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5). It **must not** use 0–4.

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);  /* all 4 bits = preemption, 0 sub-priority bits */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);             /* 5 = highest (most urgent) allowed; 6..15 also OK */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

## Why

1. **On Cortex-M, a lower number means a higher (more urgent) priority.** With `configPRIO_BITS = 4`, the STM32F4
   implements 16 levels, 0 to 15, kept in the upper 4 bits of each 8-bit priority register.

2. **FreeRTOS protects its critical sections with BASEPRI, not by turning off all interrupts.**
   `configMAX_SYSCALL_INTERRUPT_PRIORITY` is
   `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)` = `5 << 4` = `0x50`. When the kernel enters a
   critical section, it writes 0x50 to BASEPRI. That masks every interrupt at priority 5–15 and lets priorities 0–4 keep
   running.

3. **An ISR at priority 0–4 can therefore interrupt the kernel while it is changing its internal lists.** If that ISR
   called `xQueueSendFromISR()`, it would modify the queue and ready lists at the same moment and corrupt them. This leads
   to random hard faults or lockups. Priorities 0–4 are only for ISRs that **never** call FreeRTOS API functions.

4. **Priorities 5–15 are masked during kernel critical sections, so `...FromISR()` calls are safe there.** Priority 15
   (`configLIBRARY_LOWEST_INTERRUPT_PRIORITY`, also used by PendSV/SysTick) is allowed too.

5. **With `configASSERT()` defined, the port checks this at runtime.** `vPortValidateInterruptPriority()` runs inside
   `xQueueSendFromISR()`. It asserts if the current ISR's priority is above (numerically below) the limit. It also asserts
   if the priority grouping isn't all-preemption, which is why you use `NVIC_PRIORITYGROUP_4` (the STM32 HAL/CubeMX
   default with FreeRTOS). Without it, some of the bits would become sub-priority and the BASEPRI comparison wouldn't
   work as intended.

## Typical ISR usage

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (__HAL_UART_GET_FLAG(&huart2, UART_FLAG_RXNE)) {
        uint8_t c = (uint8_t)(huart2.Instance->DR & 0xFF);
        xQueueSendFromISR(uartRxQueue, &c, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```
