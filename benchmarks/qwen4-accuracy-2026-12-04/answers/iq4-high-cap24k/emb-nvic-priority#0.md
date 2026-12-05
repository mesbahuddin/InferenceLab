<thinking>
The user asks about STM32F4 (Cortex-M4), FreeRTOS with configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5.

Key point: In CMSIS, NVIC priority registers use the upper 4 bits (MSB-aligned), so priority value 5 corresponds to register value 5 << 4 = 0x50 = 80. HAL_NVIC_SetPriority takes the unshifted value (0-15) and shifts internally by __NVIC_PRIO_BITS.

FreeRTOS: interrupts that call FreeRTOS API FromISR functions must have a priority number numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (i.e., equal or lower logical priority), because base priority raising masks interrupts with priority numerically <= configMAX_API_CALL_INTERRUPT_PRIORITY.

So allowed values: 5, 6, 7, ..., 15. Not 0-4 (those must not call any FreeRTOS API, including FromISR variants).

Exact call: HAL_NVIC_SetPriority(USART2_IRQn, 6, 0); — must be >= 5. Common practice: pick 6 to leave 5 for something else, or 5. Let's give HAL_NVIC_SetPriority(USART2_IRQn, 6, 0); with subpriority 0. Or if they want the max API-call priority, 5, 0.

Also mention configMAX_API_CALL_INTERRUPT_PRIORITY = 5 (== configLIBRARY_MAX_SYSCALL... since no configassert). Also mention priority grouping: HAL default NVIC_PRIORITYGROUP_4 for FreeRTOS ports typically. Actually the STM32CubeMX FreeRTOS config typically uses NVIC_PRIORITYGROUP_4. Subpriority is irrelevant but must be 0 to be safe (only preemption priority used).

Also mention that 0x50 is what appears in the NVIC register; and that NVIC_EncodePriority could be used.

Also note: xQueueSendFromISR must be called with priority numerically >= 5, and also lower priority (higher number) interrupts that don't call API can be 0-4.

Also caution: FreeRTOS's vPortValidateInterruptPriority checks. Also on Cortex-M4, the base priority for FreeRTOS critical sections is 5 raised to... Actually FreeRTOS sets BASEPRI to configLIBRARY_LOWEST_INTERRUPT_PRIORITY (15) during... no: vPortEnterCritical sets BASEPRI to configMAX_API_CALL_INTERRUPT_PRIORITY (5). PortMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (4) = 80.

Let me also mention the "why": interrupts at priority 0..4 are above the mask threshold; if they preempt a FreeRTOS critical section and call a FromISR API, they can corrupt kernel data structures (e.g., ready lists) causing hard faults.

Also note the difference: priority 5 is the highest priority allowed to call FreeRTOS API; the lowest is 15.

Also mention: don't use 0 subpriority issues — with priority group 4, all bits are preemption.

Let me write a clear answer with a table, the exact call, and notes/gotchas (e.g., verify with configASSERT, HAL_Init uses NVIC_PRIORITYGROUP_4 typically set in HAL_MspInit / SystemInit? Actually HAL_Init sets priority grouping? No — NVIC grouping is set by the user; CubeMX-generated code calls HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4) in main typically for FreeRTOS builds).

I'll include a code snippet.

Also mention DMA/other UART things if relevant? Keep focused.

One more nuance: configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 means FreeRTOS requires that the *application* interrupt priorities are set using the same bit width; 5 is expressed in CMSIS terms (0..15) and the library shifts.

Also the check macro: configASSERT within vPortValidateInterruptPriority checks uxInterruptPriorityNumber >= configMAX_API_CALL_INTERRUPT_PRIORITY.

Write answer.

Let me be careful about the exact numeric NVIC register value: 5 << (8 - 4) = 5 << 4 = 0x50 = 80. Yes.

Also note: STM32F401/411 have only 4 priority bits? No — STM32F4 has 4 bits of priority in NVIC (8 levels of priority registers implemented in some low-end devices, but F4 has 4 bits = 16 levels). configPRIO_BITS = 4 matches. Note STM32F0/F3-Low have 2 bits.

Also mention that HAL_NVIC_SetPriority internally does: NVIC_SET_PRIORITY(IRQn, (priority << __NVIC_PRIO_BITS) | subpriority?) Actually HAL: `NVIC_SET_PRIORITY(IRQn, (uint32_t)(ucPriority << (__NVIC_PRIO_BITS - __NVIC_PRIORITY_BITS_0_7)))` hmm. Real implementation:

```c
void HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = HAL_NVIC_GetPriorityGrouping();
  HAL_NVIC_SetPriority(IRQn, ...);
  ...
  NVIC_SetPriority(IRQn, NVIC_EncodePriority(prioritygroup, PreemptPriority, SubPriority));
}
```
And NVIC_EncodePriority shifts. Fine. Note that HAL_NVIC_SetPriority requires the priority grouping to be set beforehand — worth mentioning (call HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4) first).

I'll write it out.

Format: brief answer up front, allowed values, why (mechanism), exact call, code example, gotchas. Use headers and a small table. Moderate length.
</thinking>

## Short answer

USART2 must be assigned a **preemption priority of 5 through 15** (i.e. anything ≥ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5`). Priorities 0–4 are forbidden for any ISR that calls a `…FromISR()` function.

```c
/* Highest-priority interrupt that may call FreeRTOS API is 5;
 * pick 6 for USART2 so 5 stays available for a more time-critical IRQ. */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
```

(If you want USART2 to be the *most* privileged API-calling IRQ, use `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` — that is the legal boundary value.)

## Why

**The numbers are inverted.** In the NVIC, a *lower* number = *higher* actual priority. With `configPRIO_BITS = 4`, the valid range is 0 (most aggressive) to 15 (most lazy).

**How FreeRTOS protects itself.** On Cortex-M, `portENTER_CRITICAL()` / `vPortEnterCritical()` does not disable interrupts globally — it raises `BASEPRI` to `portMAX_API_CALL_INTERRUPT_PRIORITY`. `BASEPRI` masks all interrupts whose priority number is **numerically ≤ 5**, and lets 5…15 through. That is the whole point of `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`: it defines the "interrupt horizon."

**The failure mode you're avoiding.** An ISR at priority 0–4 is *not* masked by FreeRTOS critical sections. If it preempts the kernel mid-operation (e.g. during a list removal from a ready list, or while `xQueueSend` is manipulating a queue's head/tail and critical nested count) and then calls `xQueueSendFromISR()`, it corrupts kernel data structures → memory corruption or a HardFault, often intermittently and far from the offending ISR. FreeRTOS's `vPortValidateInterruptPriority()` (active when `configASSERT` is defined) will trip on this in debug builds.

Note the asymmetry that surprises people: an ISR at priority 0–4 may still run freely — it just may not touch *any* FreeRTOS object or API, including `xTaskHigherPriorityTaskWoken` handling via `portYIELD_FROM_ISR`.

## The bit-shifting gotcha (very common bug)

The CMSIS NVIC priority registers are **left-aligned**: STM32F4 implements only the top 4 bits of each 8-bit priority byte. So logical priority `N` is written to hardware as `N << (8 - 4)`:

| Logical priority (0–15) | Value in `NVIC_IPRx` register |
|---|---|
| 0 | 0x00 |
| **5** (max syscall) | **0x50** (80) |
| **6** (your USART2) | **0x60** (96) |
| 15 | 0xF0 |

`HAL_NVIC_SetPriority()` takes the **unshifted** logical value (0–15) and shifts internally via `NVIC_EncodePriority()`. If you pass `0x60` to HAL you get nonsense — HAL will shift `0x60 << 4` and truncate. Similarly, if you touch the register directly you'd write `NVIC_SetPriority(USART2_IRQn, 6 << 4);` or better `NVIC_SetPriority(USART2_IRQn, 0x60);`.

Also, `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is expressed in *library* units (0–15 for a 4-bit implementation), which is why the FreeRTOSConfig.h comment says to keep it aligned with `configPRIO_BITS`.

## Prerequisite: set the priority grouping first

`HAL_NVIC_SetPriority()` encodes both fields using the currently configured grouping. Set group 4 (all bits preemption, 0 subpriority bits) *before* assigning priorities — this is the standard FreeRTOS-on-CM4 configuration and it removes any ambiguity:

```c
void SystemClock_Config(void);   /* ... */

/* Must come before any HAL_NVIC_SetPriority() call */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);   /* >= 5: OK for xQueueSendFromISR */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Typical layout for an F4 + FreeRTOS design:

| Priority | Role |
|---|---|
| 0–4 | FreeRTOS critical-section-safe but API-free: e.g. nothing, or hard-realtime IRQs that only poke registers/flags |
| 5 | Highest-priority IRQ allowed to call FreeRTOS API |
| 6–10 | Peripheral ISRs calling `…FromISR()`: **USART2 (6)**, SPI DMA (7), TIM encoder (8), etc. |
| 11–15 | Non-realtime / API-free: I2C, sensors, CAN error handling |

## Related notes

- **Subpriority** is irrelevant here; with `NVIC_PRIORITYGROUP_4` there are no subpriority bits, so pass `0`. Don't rely on subpriority to give ordering — FreeRTOS ignores it.
- **`configMAX_API_CALL_INTERRUPT_PRIORITY`** defaults to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5) unless you override it; that's the value the port actually compiles into the `BASEPRI` write. Keep them equal.
- **`configASSERT`**: define it (e.g. `#define configASSERT(x) assert_param(x)`) during development so `vPortValidateInterruptPriority()` catches a mis-set priority instead of you chasing a random HardFault in the field.
- **`portYIELD_FROM_ISR()`** must be called from these ISRs; the context switch happens on ISR exit, which requires the ISR to be in the API-calling band as well.
- If you need a genuinely high-priority ISR (< 5) that must feed data to a task, use the "deferred ISR" pattern: set a flag / push into a lock-free buffer at priority < 5, and let a priority ≥ 5 ISR or a task consume it.