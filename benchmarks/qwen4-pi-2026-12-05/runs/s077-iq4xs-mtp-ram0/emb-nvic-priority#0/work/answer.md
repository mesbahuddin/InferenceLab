# USART2 interrupt priority on STM32F4 + FreeRTOS (`configPRIO_BITS = 4`, `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Short answer

**Allowed: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15** (numerically **greater than or equal to** 5).
**Forbidden: 0, 1, 2, 3, 4** — these are *higher* (logically) priorities and must never call any FreeRTOS `...FromISR()` / `...Isr()` API.

The call to use (assuming no special reason to arbitrate against other serial interrupts):

```c
/* In HAL_MspInit() / your NVIC init, before enabling the IRQ */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* PreemptPriority = 5, SubPriority = 0 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

`5` is the safest choice because it is exactly `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`
("the highest priority interrupt that is allowed to call FreeRTOS API functions"). Any value
`5..15` is legal; if you want a safety margin against other IRQs you may pick e.g. `6`, but do
**not** pick anything below 5.

## Why

### 1. On Cortex‑M a *larger* number means *lower* priority

The NVIC priority is a plain unsigned integer: **0 = highest priority, 15 = lowest priority**
(4 implemented bits, `__NVIC_PRIO_BITS = 4`, so `0..15`). The Cortex‑M uses that number in the
opposite direction to the way people usually read "priority 5".

### 2. FreeRTOS critical sections are implemented with BASEPRI, not PRIMASK

FreeRTOS on Cortex‑M enters its critical sections by writing `BASEPRI` to the value that
corresponds to `configMAX_SYSCALL_INTERRUPT_PRIORITY`:

```
BASEPRI = configMAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)
        = 5 << (8 - 4) = 0x50        /* priority 5 lives in bits[7:4] of the priority byte */
```

`BASEPRI` masks *all* interrupts whose priority number is **numerically lower** (i.e. logically
more urgent) than the value in BASEPRI. With `BASEPRI = 0x50`, interrupts 0–4 are masked and
interrupts 5–15 still run.

### 3. Consequence: only ISR priorities ≥ 5 are protected from the kernel

FreeRTOS data structures (queues, semaphores, ready lists, `xTaskIncrementTick`, etc.) are only
protected while `BASEPRI` is set. Therefore:

* An ISR at priority **5..15** is always masked during a kernel critical section → it cannot
  interleave with kernel code → it *is* safe to call `xQueueSendFromISR()`,
  `xSemaphoreGiveFromISR()`, `vTaskDelayUntil()`, `xTaskResumeFromISR()`, etc.
* An ISR at priority **0..4** is *not* masked by `BASEPRI` → it can preempt a critical section that
  is halfway through modifying a queue → **list/data corruption**, a corrupted ready list, or a
  missed context switch. That is exactly the failure `configASSERT()` inside
  `vPortValidateInterruptPriority()` / `xAssert` is designed to catch:

  ```c
  /* FreeRTOS/portable/GCC/ARM_CM4F/port.c (abridged) */
  ucCurrentPriority = ucCurrentPriorityMasked(NVIC_GET_PRIORITY(ulCurrentInterrupt));
  configASSERT(ucCurrentPriority >= ucMaxSysCallPriority);
  ```

  So with priorities 0–4 you get a failed assert in debug builds and silent heap/queue
  corruption in release builds.

`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is precisely the threshold expressed in the
*HAL/library* priority units: "**the highest interrupt priority (lowest number) that may call
FreeRTOS API**".

### 4. Why the "5" needs no bit shifting here

`configPRIO_BITS = 4` equals the STM32F4's `__NVIC_PRIO_BITS = 4`, so the library priority units
and the HAL preemption‑priority units are identical and **no manual shift is required**. The HAL
does the placement into bits[7:4] itself:

```c
/* stm32f4xx_hal.c */
void HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  ...
  tmp = (NVIC_PRIO) << (4UL - NVIC_PRIO_BITS);   /* = << 0 on STM32F4 */
  NVIC_SetPriority((IRQn_Type)(int32_t)IRQn, tmp);
}
```

⚠️ Do **not** write `HAL_NVIC_SetPriority(USART2_IRQn, 5 << 4, 0)` — with 4 priority bits that
would shift out of the field and fail the `IS_NVIC_PREEMPT_PRIORITY` assertion. (The shift would
only be needed on a part with fewer implemented bits than `configPRIO_BITS`, or if you used the
bare CMSIS `NVIC_SetPriority()` with a value already in "library" units.)

### 5. Set the priority grouping so 4 bits are preemption bits

For the "5..15" reasoning to hold, USART2 must actually get 4 bits of *preemption* priority
(no sub‑splitting). Use group 4 (all 4 bits preemption, 0 bits sub) — this is what FreeRTOS
recommends — or keep subpriority at 0 with any grouping:

```c
/* Once for the whole application, e.g. in HAL_MspInit() */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);   /* 4 bits preempt, 0 bits sub */
```

## Complete example

```c
/* ---- stm32f4xx_it.c -------------------------------------------------- */
void USART2_IRQHandler(void)
{
    uint8_t  byte;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if ((USART2->SR & USART_SR_RXNE) != RESET)
    {
        byte = (uint8_t)(USART2->DR & 0xFFU);      /* read DR clears RXNE */

        /* Legal only because USART2 priority (5) >= 5 */
        if (xQueueSendFromISR(xUartRxQueue, &byte, &xHigherPriorityTaskWoken) != pdTRUE)
        {
            /* queue full: drop byte or count the overrun */
        }
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);  /* request context switch if needed */
}

/* ---- main.c / HAL setup --------------------------------------------- */
void MX_GPIO_Init_USART2_Nvic(void)
{
    HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);  /* all 4 bits = preempt */
    HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);             /* 5 <= priority <= 15  */
    HAL_NVIC_EnableIRQ(USART2_IRQn);
}
```

Matching `FreeRTOSConfig.h` fragment for reference:

```c
#define configPRIO_BITS                                 4  /* STM32F4 __NVIC_PRIO_BITS   */
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY        15  /* lowest priority (largest #) */
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY   5   /* highest priority (smallest #)
                                                              allowed to call FreeRTOS API */
#define configKERNEL_INTERRUPT_PRIORITY (configLIBRARY_LOWEST_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)) /* 0xF0 */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)) /* 0x50 */
```

## Rules of thumb to remember

| NVIC preempt priority (0–15) | Calls FreeRTOS API from ISR? | Notes |
|---|---|---|
| 0–4 | **No** | Not masked by BASEPRI; can tear kernel data structures. Use only for hard‑real‑time / bare‑metal‑style ISRs. |
| 5 | Yes — highest allowed | `== configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`; the usual pick. |
| 6–15 | Yes | Also fine; larger number = less urgent, more chance of being delayed by other ISRs. |

* Priority `0xF0` (`configKERNEL_INTERRUPT_PRIORITY`) belongs to the kernel's own
  `SVC`/`PendSV`/`SysTick` vectors — never use it for peripheral interrupts.
* If you genuinely need an interrupt *faster* than 5, it must contain **zero** FreeRTOS API calls:
  latch the data into a lock‑free buffer/flag and let a priority‑5 ISR or task do the `xQueue*` work.
* Keep the subpriority at `0` unless you have a documented reason; it never buys you anything
  against FreeRTOS and makes the priority comparison with `BASEPRI` harder to reason about.
