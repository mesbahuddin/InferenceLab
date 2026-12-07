# USART2 NVIC preemption priority with FreeRTOS (STM32F4, configPRIO_BITS = 4)

## Allowed range

USART2 may use preemption priority values **5–15**. Values **0–4 are disallowed** (any ISR calling `xQueueSendFromISR()` must not run at a priority numerically lower than the max-syscall threshold).

## Why

- **Deriving `configMAX_SYSCALL_INTERRUPT_PRIORITY`:** it is the highest-urgency interrupt priority that FreeRTOS kernel code can tolerate being masked by. It is computed by shifting the library constant into the bits the NVIC actually implements:

```c
/* The NVIC priority field is 8 bits wide but the value is stored
   left-justified: the STM32F4 implements only the top configPRIO_BITS (4)
   of those bits and the low nibble is unimplemented (reads as zero).
   Shift the library constant into the implemented MSBs so it sits on the
   hardware scale: */
configMAX_SYSCALL_INTERRUPT_PRIORITY =
    configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS);
/* = 5 << (8 - 4) = 5 << 4 = 0x50 */
```

  So the library constant 5 (NVIC scale, "logical") becomes **0x50** on the hardware 8-bit priority field.

- **Lower number = higher urgency:** On Cortex-M, the NVIC compares priority numerically — a *smaller* value preempts a *larger* one. Priority 0 is the most urgent, 15 the least (with 4 implemented bits, only values 0–15 exist after grouping).

- **BASEPRI masking in critical sections:** When the kernel enters a critical section, it raises **BASEPRI** to `configMAX_SYSCALL_INTERRUPT_PRIORITY` (0x50). BASEPRI masks all interrupts whose priority value is **numerically greater than or equal to** BASEPRI (0x50–0xF0, i.e. priorities 5–15) — exactly the interrupts that are allowed to call FreeRTOS API functions, so masking them inside a critical section is safe. Interrupts 0–4 (numerically more urgent than the threshold) remain **enabled**, which is why they must never call any `FromISR` API.

- **What goes wrong with a disallowed priority (0–4):** An ISR at priority 0–4 is **never masked** — it can preempt the kernel mid-critical-section. If its handler calls `xQueueSendFromISR()` (or any `FromISR` API), it can corrupt kernel lists/state, breaking list integrity, causing wrong scheduling decisions, or hard-faulting. FreeRTOS detects this via a check in **`vPortValidateInterruptPriority()`**, which is invoked at the entry of every `FromISR` API (including `xQueueGenericSendFromISR`, which `xQueueSendFromISR` maps to) through the macro **`portASSERT_IF_INTERRUPT_PRIORITY_INVALID()`** — that macro expands to `vPortValidateInterruptPriority()` in the Cortex-M ports:

```c
/* inside vPortValidateInterruptPriority() (portable/GCC ARM_CM4F port): */
configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
configASSERT( ( portAIRCR_REG & portPRIORITY_GROUP_MASK ) <= ulMaxPRIGROUPValue );
/* First assert: the calling ISR's priority must be numerically >=
   configMAX_SYSCALL_INTERRUPT_PRIORITY (kernel-safe to call the API).
   Second assert: the NVIC priority grouping must not allocate any of
   the implemented priority bits to subpriority — all bits must be
   preemption bits, so BASEPRI comparisons are purely preemption-based. */
```

  With priority < 5, the `configASSERT( ucCurrentPriority >= ucMaxSysCallPriority )` in `vPortValidateInterruptPriority()` fails.

## Required NVIC priority grouping (STM32)

All implemented bits must be **preemption** priority (no subpriority bits), or BASEPRI comparisons won't match:

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4); /* 4 preemption bits, 0 sub */
```

This is set once in `HAL_Init()` (in `stm32f4xx_hal.c`), giving 4 bits of preemption priority — matching `configPRIO_BITS = 4`.

## Exact configuration for USART2

```c
/* USART2 runs at priority 5 — the most urgent FreeRTOS-safe level */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0); /* 5 = preemption, 0 = subpriority */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```