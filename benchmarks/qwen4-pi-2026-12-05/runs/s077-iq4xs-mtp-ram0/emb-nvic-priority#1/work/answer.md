# USART2 NVIC priority for a FreeRTOS interrupt handler on STM32F4

## Short answer

USART2 may use **preemption priorities 5, 6, 7, 8, 9, 10, 11, 12, 13, 14 or 15** —
i.e. any value in the range **`5 <= priority <= 15`**.
Values **0–4 are illegal** for this handler.

The exact call (with a 4-bit preemption grouping):

```c
/* Once, at startup (typically inside HAL_MspInit() or before any IRQ is enabled): */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);   /* 4 bits preempt, 0 bits sub */

/* USART2 owns xQueueSendFromISR(), so it must NOT be numerically above
   configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (= 5). */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* 5 = preemption priority, 0 = subpriority */
```

Prefer `5` (the *highest* priority that is still legal) if you want the most
responsive serial handling; pick a larger number (e.g. `8`–`15`) only if other
FreeRTOS-aware ISRs must be able to preempt it.

---

## Why

### 1. `configPRIO_BITS = 4` → 16 levels, 0 is the most urgent

`configPRIO_BITS = 4` means Cortex-M's NVIC priority register field is 4 bits wide
(the STM32F4 implements only the top 4 bits of the 8-bit `IP` register; the bottom 4
bits are hardwired to 0 and read back as 0). That gives **16 implementable priority
levels, numbered 0…15**.

Cortex-M is *inverted*: **a smaller number is a higher (more urgent) priority**.
So priority `0` is the most urgent of all, and `15` is the least urgent.
FreeRTOS uses this fact for the classic "base priority" trick — all kernel-aware
interrupts sit *below* the kernel's critical-section priority so they can never
corrupt kernel data structures.

### 2. `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is the ceiling of legality

That macro is defined (by convention and by every FreeRTOS/STM32 port) as **the
numerically lowest — therefore highest-priority — NVIC value that is allowed to call
a `...FromISR()` / `...FromIT()` API.**

FreeRTOS critical sections mask all interrupts whose priority value is *numerically
less than* `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (they raise `BASEPRI` to
that value). Consequently:

* Priority `0–4` → **masked** while the scheduler is in a critical section. If their
  ISR called `xQueueSendFromISR()`, the queue would be touched while a list update
  was already half-finished → corrupted linked lists, wrong `pxHigherPriorityTaskWoken`
  handling, lost/duplicated items, hard faults. FreeRTOS forbids this and asserts on it.
* Priority `5–15` → **not masked** by the kernel, so the ISR runs outside critical
  sections and may safely call `xQueueSendFromISR()`, `xSemaphoreGiveFromISR()`,
  `vTaskNotifyGiveFromISR()`, etc.

So the allowed set for USART2 is `5…15`, exactly the complement of `0…4`.

### 3. The rule generalises

| ISR priority (4-bit) | Can call `...FromISR()` / FreeRTOS API? | Notes |
| --- | --- | --- |
| 0 – 4 | **No** | Above the kernel's critical-section mask. Only plain register handling / flag clearing. Must be short. |
| **5** | **Yes** | The most urgent legal value — best responsiveness. **Recommended for USART2.** |
| 6 – 14 | Yes | Legal; can be preempted by higher-priority kernel-aware ISRs. |
| 15 | Yes | Least urgent, always safe. |

Note that `0–4` are not "wasted": ISRs such as a time-critical motor-pulse or a
raw ADC/DMA-completion handler that never touches the kernel may legitimately use
them. They just must never touch a FreeRTOS API.

### 4. Practical STM32F4 specifics (the usual traps)

1. **Priority grouping must be 4-bit preemption.** `HAL_NVIC_SetPriority(irq, preempt, sub)`
   splits its two arguments according to the grouping set by
   `HAL_NVIC_SetPriorityGrouping()`. With `NVIC_PRIORITYGROUP_4` you get 4 preemption
   bits and 0 sub-bits, so `(5, 0)` writes exactly the value 5 into the 4-bit field.
   If you leave the default `NVIC_PRIORITYGROUP_0` (0 preempt / 4 sub), the number you
   pass is interpreted as a *sub*priority and your FreeRTOS-aware ISRs will **not** be
   ordered the way `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` assumes.
2. **`HAL_NVIC_SetPriority()` takes the un-shifted "library" value** (0–15 here). Do *not*
   shift it left yourself. `HAL_NVIC_SetPriorityGrouping()` / the HAL compute the
   hardware register value as `priority << (8 - __NVIC_PRIO_BITS)` internally.
   (In FreeRTOSConfig.h you will see `configMAX_SYSCALL_INTERRUPT_PRIORITY` defined as
   `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)` — that shifted
   form is the *register* value; you only ever pass the library value to HAL.)
3. **Enable `configASSERT` in the debug build.** FreeRTOS's Cortex-M port asserts
   (`configASSERT( uxPortInterruptNesting )`-style check
   `xPortIsInsideInterrupt` + priority comparison in `xQueueGenericSendFromISR`) if an
   ISR with priority numerically below the syscall ceiling calls a FromISR API — this is
   how you catch a mis-set NVIC priority immediately instead of debugging random
   corruption.
4. **SysTick / PendSV** are set by the kernel (or, if you set them yourself, put them at
   the least urgent level, e.g. `HAL_NVIC_SetPriority(SysTick_IRQn, 15, 0)`), so that any
   legal ISR can preempt them.
5. **USART2 IRQ number** must match your device: `USART2_IRQn` on STM32F407/F429 etc.;
   on STM32F4x7 some USART2 remaps are still `USART2_IRQn`, but always copy the
   `IRQn` from your startup/`stm32f4xx.h`.
6. **Enable it in NVIC** as well — `HAL_NVIC_SetPriority()` alone does not unmask the
   interrupt; the HAL UART init (`HAL_UART_Init` → `HAL_NVIC_EnableIRQ`) or an explicit
   `HAL_NVIC_EnableIRQ(USART2_IRQn);` does that.

---

## Full working example

```c
/* ---- FreeRTOSConfig.h (relevant lines) ---- */
#define configPRIO_BITS                                 4
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY        15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY   5
/* register-space ceiling used by the kernel itself */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY \
        ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )
/* kernel-managed SysTick/PendSV go to the least urgent level */
#define configKERNEL_INTERRUPT_PRIORITY \
        ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )
#define configMAX_PRIORITIES                           7

/* ---- main.c / stm32f4xx_it.c ---- */
void MX_GPIO_Init(void);
void SystemClock_Config(void);

void app_nvic_setup(void)
{
    /* All 4 available bits are preemption bits, no subpriority bits. */
    HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

    /* USART2 calls xQueueSendFromISR(): must be >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY. */
    HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption = 5, sub = 0 */
    HAL_NVIC_EnableIRQ(USART2_IRQn);

    /* Kernel ticks at the lowest urgency. */
    HAL_NVIC_SetPriority(SysTick_IRQn, 15, 0);
}

void USART2_IRQHandler(void)
{
    /* Legal: this ISR runs at a priority the kernel does not mask. */
    uint8_t byte;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (HAL_UART_Receive_IT(&huart2, &byte, 1) == HAL_OK) {
        /* non-blocking hand-off to the rx task */
        (void)xQueueSendFromISR(xRxQueue, &byte, &xHigherPriorityTaskWoken);
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

/* An ISR that must NOT call any FreeRTOS API (priority 0..4 only, if used at all): */
void EXTI0_IRQHandler(void)   /* hypothetical fast, non-kernel ISR */
{
    HAL_GPIO_EXTI_IRQHandler(GPIO_PIN_0);   /* just clear flags / set a volatile */
}
```

### If you need subpriorities instead

```c
/* 3 preemption bits + 1 sub bit: only 8 distinct preemption levels (0..7) exist.
   The syscall ceiling still applies to the *preemption* value. */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_3);
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption 5 (legal), sub 0 */
```

With grouping 3 you lose half your preemption levels, so it is almost always the wrong
trade-off on a FreeRTOS build where you already need `0…4` for non-kernel ISRs and
`5…15` for kernel ISRs — keep `NVIC_PRIORITYGROUP_4`.

---

## One-line summary

Because `configPRIO_BITS = 4` the NVIC offers 16 levels (0 = most urgent … 15 = least
urgent), and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is the most urgent level
the kernel still leaves unmasked — so USART2, which calls `xQueueSendFromISR()`, must be
assigned a **numerically-greater-or-equal** priority, i.e. **5–15**, ideally the most
responsive legal value: `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` with
`HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`.