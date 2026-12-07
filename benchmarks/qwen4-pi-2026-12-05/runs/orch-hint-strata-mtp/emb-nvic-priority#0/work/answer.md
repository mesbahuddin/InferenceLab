# USART2 NVIC Preemption Priority with FreeRTOS (Cortex-M4, STM32F4)

## 1. Which preemption priority values (0–15) may USART2 use?

USART2's ISR may call `xQueueSendFromISR()` only if its **preemption priority is numerically ≥ 5**, i.e.

**Allowed values: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15.**

Values **0–4 are forbidden** for any interrupt that calls a FreeRTOS "FromISR" API function.

## 2. Why?

### Cortex-M priority numbering direction

On Cortex-M, **smaller numerical priority = higher actual priority**. Priority 0 is the most
urgent; with 4 implementable bits (`configPRIO_BITS = 4`, typical for STM32F4), the hardware
priority values occupy the top 4 bits of the 8-bit priority register, giving the 16 logical
levels 0–15 (the HAL shifts the logical value left by `8 - 4 = 4`, so logical 5 is `0x50` in the register).

### How FreeRTOS derives `configMAX_SYSCALL_INTERRUPT_PRIORITY`

FreeRTOS converts the library-specified maximum syscall priority into the hardware value:

```c
/* configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 (the *least* urgent
   interrupt allowed to call FreeRTOS API) */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( 5U * (1UL << (8 - configPRIO_BITS)) )
/* = 5 << 4 = 0x50 */
```

This value is loaded into the **BASEPRI** register when the kernel enters a critical section
(scheduling suspended, or when modifying kernel data structures such as a queue). BASEPRI = N
**blocks (masks) all interrupts whose priority value is numerically ≥ N** — i.e. equal or *less*
urgent interrupts are held off — while more urgent interrupts (numerically *lower* than N) still
fire. So BASEPRI = 0x50 masks hardware priorities 0x50–0xF0 (logical 5–15) and leaves 0x00–0x4F
(logical 0–4) unmasked.

This is exactly why the 5–15 / 0–4 split matters: interrupts at priorities **5–15 are safe**
because the kernel can always mask them during a critical section (0x50–0xF0 are ≥ the BASEPRI threshold of 0x50),
so they can never observe inconsistent kernel state. Interrupts at priorities **0–4 are unsafe**
because BASEPRI = 0x50 leaves them unmasked — they can preempt even the kernel's critical sections.

### What goes wrong with a disallowed value (0–4)

If USART2 were configured at, say, priority 3 (hardware value 0x30):

- BASEPRI = 0x50 would **not** mask USART2, so it could fire in the middle of a kernel
  critical section (e.g., while a list is being updated or while a queue is momentarily
  inconsistent).
- `xQueueSendFromISR()` would then corrupt FreeRTOS data structures or lose/wake the wrong
  task — classic heap/list corruption, hard faults, or scheduler misbehavior that appears
  randomly under load.

The kernel guarantees correctness only for interrupts it can mask, i.e. those with
priority numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY` (= 5 here).

### The `configASSERT` check

FreeRTOS enforces this rule through `configASSERT()`, implemented in the Cortex-M port by
`vPortValidateInterruptPriority()` (called from the `FromISR` API paths / when yielding from
an ISR, and also safe to call manually from your own ISR). It reads the currently-active
interrupt number from the NVIC ICSR, looks up its priority, and asserts:

```c
/* FreeRTOS-Kernel, portable/GCC/ARM_CM4F/port.c */
void vPortValidateInterruptPriority( void )
{
    ulCurrentInterrupt = ulPortGetInterruptNumber();   /* active IRQ from ICSR */
    ucCurrentPriority  = ucPortGetPriority( ulCurrentInterrupt );

    configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );  /* >= 0x50 here */
    ...
}
```

In the real port.c, both operands are **raw 8-bit register values**, not logical levels:
`ucCurrentPriority` is the byte read from the NVIC priority register for the active IRQ (e.g.
`0x50` for USART2 at logical priority 5), and `ucMaxSysCallPriority` is `configMAX_SYSCALL_INTERRUPT_PRIORITY`
itself (`0x50`), unshifted. So the assert effectively checks `0x50 >= 0x50`. The function also
validates the priority **grouping**: it asserts that the AIRCR PRIGROUP field is `<=`
`ulMaxPRIGROUPValue`, i.e. it requires *all* priority bits to be preemption bits
(`NVIC_PRIORITYGROUP_4` on STM32). This validation runs from `xQueueSendFromISR()` via
`portASSERT_IF_INTERRUPT_PRIORITY_INVALID()`. If USART2 ran at priority 0–4 and called
`xQueueSendFromISR()`, this assert fires (landing in `vAssertCalled()` → breakpoint/halt), which
is exactly how the misconfiguration is caught in debug builds. If asserts are disabled, the
failure becomes silent memory corruption instead — which is why the rule must be designed in,
not just asserted.

### NVIC priority grouping requirement on STM32 (HAL)

`HAL_NVIC_SetPriorityGrouping()` must be set so that **all 4 bits are preemption priority and
0 bits are subpriority**:

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4); /* 4 bits preempt, 0 bits sub */
```

This is required because FreeRTOS masks on the whole 8-bit BASEPRI value; only if the entire
priority is preemption (no subpriority bits) does the "preemption priority ≥ 5" rule map
cleanly onto BASEPRI. With `NVIC_PRIORITYGROUP_4`, the `Priority` argument of
`HAL_NVIC_SetPriority()` is exactly the logical preemption level used above.

`HAL_NVIC_SetPriorityGrouping()` is **not** called from `FreeRTOSConfig.h`; on STM32 it is set up
in `HAL_Init()`/`main()` before the scheduler starts — STM32CubeMX's generated `HAL_Init()` sets
`NVIC_PRIORITYGROUP_4`.

## 3. Exact HAL configuration calls

```c
/* In NVIC priority grouping: all 4 bits preemption, 0 bits subpriority
   (mandatory for FreeRTOS on Cortex-M) */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

/* USART2 at preemption priority 5 == configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY.
   HAL left-aligns it to 0x50 in the 8-bit register. The ISR may now safely call
   xQueueSendFromISR(); any value 5..15 would also be legal, 5 is the most urgent
   legal choice. */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

## Summary

| Item | Value |
|---|---|
| Allowed preemption priorities | 5–15 (numerically ≥ 5) |
| Forbidden priorities | 0–4 (NOT masked by BASEPRI = 0x50, so they can preempt the kernel and corrupt it) |
| `configMAX_SYSCALL_INTERRUPT_PRIORITY` | `5 << (8 - 4)` = `0x50` |
| Required priority grouping | `NVIC_PRIORITYGROUP_4` |
| Call used | `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0)` + `HAL_NVIC_EnableIRQ(USART2_IRQn)` |
