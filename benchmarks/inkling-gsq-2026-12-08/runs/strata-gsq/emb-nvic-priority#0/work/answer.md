# USART2 priority in an STM32F4 / FreeRTOS project

**USART2 may only use NVIC preemption priority values 5 through 15 (i.e. numerically >= `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`). Values 0-4 are not allowed, and the reset default (0) must never be kept.**

## Why

`xQueueSendFromISR()` is a FreeRTOS *ISR-safe* API. The FreeRTOS Cortex-M port (ARM_CM3/CM4 port used with the STM32F4) requires that ISR-safe API functions be called **only from interrupts assigned a priority numerically equal to or higher than the configured maximum syscall priority** (numerically higher value = lower urgency on the 0-15 scale):

- The port raises the `BASEPRI` register to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (= 5) while the ISR is inside the API's critical section. `BASEPRI = 5` masks every interrupt whose priority value is >= 5 (priorities 5-15), so those interrupts cannot nest into the API's critical section. Only the interrupts that may call FreeRTOS APIs (priorities 5-15) are covered by this masking.
- Interrupts at priorities 0-4 are **never** masked by the kernel (they can preempt anything, including another interrupt calling the same API). Calling a FreeRTOS API from them would break the atomicity the port relies on, and with `configASSERT` enabled the port fails its priority check (`ucCurrentPriority >= ucMaxSysCallPriority`). Interrupts that use the FreeRTOS API must not be left at the reset default of 0 for the same reason.
- With `configPRIO_BITS = 4`, the achievable range is 0-15, so the legal set for USART2 is **5-15**. Priority 5 is the most urgent legal value and is the standard choice, equal to the configured threshold.

## Exact call

The priority is set as the *preemption* priority (0 = highest). With the current STM32 HAL signature:

```c
HAL_NVIC_SetPriority(USART2_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY, 0);
/* evaluates to: HAL_NVIC_SetPriority(USART2_IRQn, 5, 0); */
```

(For HAL versions whose `HAL_NVIC_SetPriority()` takes only `(IRQn, Priority)`, the equivalent call is `HAL_NVIC_SetPriority(USART2_IRQn, 5);`.)

Do **not** keep the default priority 0 - that is the most urgent programmable level and is explicitly invalid for an interrupt that calls FreeRTOS APIs. In the 3-argument call, the second argument is the preemption priority (`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`) and the third argument is the sub-priority; on a 4-bit STM32F4 with the usual `NVIC_PRIORITYGROUP_4` splitting there is no sub-priority, so 0 is required/ignored.
