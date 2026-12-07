# USART2 NVIC priority for a FreeRTOS application (STM32F4)

## Allowed preemption priority values

USART2 may use preemption priority values **5 through 15** (numerically ≥ 5). Values **0–4 must NOT be used** by USART2 if its handler calls `xQueueSendFromISR()`.

## Why

FreeRTOS relies on a base priority mask configured by
`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`:

- FreeRTOS calls `portDISABLE_INTERRUPTS()`/`portENABLE_INTERRUPTS()` inside critical sections and when deferring task switching. On Cortex-M these disable only interrupts at priority levels **numerically lower than 5** (i.e. logically *higher* priority: 0–4). Interrupts at priority 5–15 remain enabled inside critical sections.
- `xQueueSendFromISR()` is a "FromISR" API, so it may only be called from an interrupt whose NVIC priority is **numerically greater than or equal to** `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. priority ≥ 5 in NVIC numbering). If an interrupt at priority 0–4 called a FromISR API, it could fire while FreeRTOS is inside a critical section, corrupting kernel data structures (e.g. the deferred-ready list, queue bookkeeping) — the kernel assumes such interrupts can never preempt it.
- Note that on Cortex-M **smaller numbers mean higher logical priority**, so "priority 5" is a *low* (slow) interrupt and 0 is the highest. The rule is: **only high-priority interrupts (numerically ≥ 5) may touch FreeRTOS APIs**; interrupts numerically 0–4 run "above" FreeRTOS and must be pure/lock-free.

With `configPRIO_BITS = 4`, NVIC priorities range from 0 to 15, which matches the STM32F4's 4 implementation bits (`__NVIC_PRIO_BITS = 4`). Since `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`, the mask is set at level 5 (see the shift discussion below).

## The exact HAL call

```c
/* Priority 5 is the highest priority that may call FreeRTOS APIs.
 * Signature: HAL_NVIC_SetPriority(IRQn, PreemptionPriority, SubPriority)
 * On STM32F4 (__NVIC_PRIO_BITS = 4), NVIC_PRIORITY_BASE = 0x0F << (4 - 4) = 0,
 * so the value passed is used as-is (no shifting needed). */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);

/* Then enable the interrupt in the NVIC */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Summary: **preemption priorities 5–15 are legal; 5 is the most aggressive allowed. Recommended call: `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);`** (a sub-priority of 0 is typical; any sub-priority 0–15 works, but keep the preemption priority ≥ 5).

## Caveats

- The value 5 must equal `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`; this is what FreeRTOS writes into the BASEPRI register mask. If `configPRIO_BITS` and `__NVIC_PRIO_BITS` differ, the library value would need shifting, but on STM32F4 both are 4, so no shift occurs.
- Any interrupt with priority 0–4 must avoid all `FromISR`/kernel APIs (`xQueueSendFromISR`, `vTask YieldFromISR`, `xSemaphoreGiveFromISR`, etc.) and instead use plain register access or flag variables.