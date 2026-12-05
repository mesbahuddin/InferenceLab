<thinking>
The user asks about STM32F4 (Cortex-M4), configPRIO_BITS = 4, so 16 priority levels 0-15 (actually implemented priority levels — on STM32F4 only 4 bits of the 8-bit priority field are implemented, so values are multiples of... actually HAL takes priority as the raw value shifted). Let me carefully explain.

Key facts:
- FreeRTOS Cortex-M port: interrupts that call FreeRTOS "FromISR" APIs must have a priority number (numerically) greater than or equal to configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY — i.e., logically lower priority than (or equal to) the max syscall interrupt priority.
- With configPRIO_BITS = 4, valid priority values are 0..15.
- configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 means the lowest priority (numerically highest) interrupt that can call FromISR APIs is 5. So allowed numeric values: 5, 6, 7, ..., 15.
- Interrupts with priority 0..4 (higher priority than the max syscall) must NOT call any FreeRTOS API — they must be truly isolated (they can't be masked by FreeRTOS critical sections since FreeRTOS uses BASEPRI to mask priorities ≥ 5).
- Important subtlety: NVIC priority grouping on STM32F4: 4 bits for priority means 16 preemption levels. Typically HAL uses NVIC_PRIORITYGROUP_4 (all 4 bits preemption, 0 sub). HAL_NVIC_SetPriority takes the unshifted value which it internally shifts left by (8 - __NVIC_PRIO_BITS) = 4. So HAL_NVIC_SetPriority(USART2_IRQn, 6, 0) works — sub priority is ignored when priority grouping is 4 (must pass 0).

Also mention: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (8 - 4) = 0x50 = 80, used for BASEPRI.

Also mention practical consideration: pick a priority that leaves room for higher-priority time-critical ISRs; USART2 at priority 6 or lower is common. Also note the "must be ≥ 5" means the ISR can be masked by FreeRTOS critical sections, ensuring the queue-protected data isn't corrupted.

Also caveat: FreeRTOS kernel updates — older versions had a bug with the Cortex-M4 port requiring priority strictly greater than? No, standard rule: "the priority of the interrupt must be numerically equal to or greater than configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY". In some ports there's the requirement that the interrupt priority must be at least one lower... Actually there was a historical note about "Interrupts that use FreeRTOS API must have priority at or below configMAX_SYSCALL_INTERRUPT_PRIORITY" — FreeRTOS docs: "the priority of the interrupt must be set to a value equal to, or numerically greater than, the configured value." So 5..15 inclusive.

Also note: on the STM32F4, the priority field bits [7:4] are implemented; HAL shifts. If you use NVIC_SetPriority directly (CMSIS) you must pass the shifted value 0x50 = 5<<4.

Let me write the answer with:
1. The rule and rationale (BASEPRI masking).
2. Allowed values: 5–15.
3. Prohibited: 0–4.
4. Exact call: HAL_NVIC_SetPriority(USART2_IRQn, 6, 0); (with grouping 4). Explain the shift, and CMSIS equivalent NVIC_SetPriority(USART2_IRQn, 5 << (8 - 4)) = 0x50.
5. Also configASSERT in the ISR: configASSERT(xQueueSendFromISR(...)).
6. Mention grouping must be NVIC_PRIORITYGROUP_4 typically; and sub-priority ignored.

Also mention that a common gotcha: people write HAL_NVIC_SetPriority(USART2_IRQn, 0, 0) thinking "highest priority" and then get corrupted queues / hard faults.

Also mention that if FreeRTOS is used with 15 levels of priorities, and configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY=5, then 0-4 reserved for time-critical ISRs that never touch FreeRTOS.

Let me include a table. Also note priority 15 is the lowest possible.

I'll write the answer concisely but completely.

Let me also compute configMAX_SYSCALL_INTERRUPT_PRIORITY = 0x50.

Also mention: the actual register value written is 0x60 for priority 6.

Also maybe mention that CubeMX generates HAL_NVIC_SetPriority(USART2_IRQn, 0, 0) by default and you must change it — and CubeMX will warn "...priority must be >= 5" — actually CubeMX has a check for FreeRTOS.

Also worth mentioning: HAL itself uses some interrupts; and SysTick is set to... In FreeRTOS port for CM4, SysTick priority is set to configKERNEL_INTERRUPT_PRIORITY (or tskKERNEL_PRIORITY) which is lowest priority typically (0x0F << 4). Actually FreeRTOS sets SysTick to configMAX_SYSCALL... Let me recall: In FreeRTOS V9+/V10, `vPortSetupTimerInterrupt()` sets SysTick priority to portYIELD_FROM_ISR... Actually the code sets `*(portSYSTICK_BASEPRI)`... The Cortex-M4 port: SysTick handler priority is set to `configMAX_SYSCALL_INTERRUPT_PRIORITY` — no wait. In FreeRTOS's CM4 port (port.c), there's:

```c
    /* Set the SysTick priority so it is highest of all FreeRTOS interrupts... */
```
Hmm. Historically, `xPortStartScheduler` sets SysTick reload and then enables. In FreeRTOS V10, `vPortSetupTimerInterrupt()` includes:
```c
    /* Setup SysTick Timer... */
```
and in the port for Cortex-M, SysTick priority is set in `vPortSVCHandler`? Actually the known fact: FreeRTOS sets SysTick and PendSV priorities to the lowest priority (0x0F for 4 bits) — well, PendSV must be the lowest priority (highest number) typically? Actually PendSV priority is usually set to the lowest possible so that it runs after all other ISRs. FreeRTOS's `xPortStartScheduler` sets PendSV to lowest priority in some versions. In the official FreeRTOS CM4 port, PendSV priority is set by the user? Let me not go too deep — I'll mention it as a note: PendSV and SysTick are typically set to the lowest priority (15) and must not be changed by the user. Actually in the official port, `vPortSVCHandler`... The known: FreeRTOS doesn't set PendSV/SysTick priority itself in recent versions; CubeMX sets PendSV to 15 and SysTick to 0 (HAL default). Hmm, CubeMX sets SysTick priority to 0 (highest) for HAL timebase. That's a known gotcha: HAL's SysTick at priority 0 conflicts... Actually HAL TimeBase uses SysTick with priority 0 by default in CubeMX; if FreeRTOS uses SysTick for the tick, you can't have both — typically you use HAL_GetTick via FreeRTOS xTaskGetTickCount or set SysTick priority appropriately. I'll keep it brief — mention PendSV/SysTick at 15 as a note but be careful not to state something wrong. I'll say: PendSV and SysTick are used by the kernel and are left at the lowest priority by the port (don't raise them).

Let me double-check the FreeRTOS Cortex-M port: in `port.c` for ARM_CM4F:

```c
void vPortSetupTimerInterrupt( void )
{
...
}
```
And in `xPortStartScheduler`:
```c
    /* Start the scheduler... */
```
And there's this in FreeRTOSConfig.h guidance: "configMAX_SYSCALL_INTERRUPT_PRIORITY". The kernel's own interrupts (PendSV, SysTick) are set by the user typically to the lowest priority. In FreeRTOS V10.3+ there's `vPortEnableInterrupts`... I recall the CM7/CM33 ports set PendSV to lowest. For safety I'll say "PendSV must be the lowest (or equal-lowest) priority so ISRs can preempt... " Hmm, actually PendSV priority: it must be lower priority than all interrupts that call FromISR APIs? Not strictly required, but it's standard practice for PendSV to be at the lowest priority (highest number). FreeRTOS docs say: "The Cortex-M port ... PendSV and SysTick handlers are typically given the lowest priority." I'll phrase softly: "leave PendSV/SysTick at the lowest priority as the port expects."

Actually, in the official FreeRTOS kernel (V10), for Cortex-M ports, `prvSetupTimerInterrupt()` in port.c doesn't set priority; but `xPortSetInterruptMask`... Let me just say the kernel's PendSV priority should be set low (e.g., 15) — commonly done by the port or startup code. I'll frame it as "the port/CubeMX normally sets PendSV to 15". That's true for CubeMX-generated FreeRTOS projects: CubeMX sets PendSV priority to 15? Actually CubeMX sets PendSV to 0 in some versions... There was a known CubeMX issue where PendSV/SysTick were set to priority 0 causing problems. Hmm. I'll keep this note brief and hedged: "PendSV/SysTick are owned by the kernel; keep them at the lowest priority (15) and don't raise them."

Now, about HAL_NVIC_SetPriority and shifting: HAL's implementation:

```c
void HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup;
  ...
  /* Check the priority group */
  ...
  /* Set the priority value */
  NVIC_SetPriority(IRQn, ...);
}
```
It takes the unshifted values 0..15 when the grouping gives 4 bits preemption. It computes based on NVIC_PRIORITYGROUP_x. If NVIC_PRIORITYGROUP_4 (0x300), all 4 bits preemption, sub must be 0. HAL asserts if SubPriority != 0 in that case.

The register value written for preempt priority 6 with 4 bits: 6 << 4 = 0x60.

Good. Also note that with grouping_4, sub priority 0.

Also, if you call CMSIS NVIC_SetPriority directly you must pre-shift: NVIC_SetPriority(USART2_IRQn, 6u << (8u - configPRIO_BITS)) → but careful, configPRIO_BITS is a FreeRTOS config; use 4 or __NVIC_PRIO_BITS from the device header.

I'll also mention the assert to add:

```c
void USART2_IRQHandler(void)
{
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;
  ...
  configASSERT(xQueueSendFromISR(qRx, &byte, &xHigherPriorityTaskWoken) == pdPASS);
  portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);
}
```

Also mention that xQueueSendFromISR from an ISR at priority 5..15 is safe because FreeRTOS masks interrupts up to configMAX_SYSCALL_INTERRUPT_PRIORITY via BASEPRI in critical sections, so the queue's integrity is preserved.

Let me also mention a caveat: the "5" comes from the FreeRTOSConfig.h; the reason 0–4 are forbidden is those can run even inside a critical section (BASEPRI=0x50 doesn't mask them), so a context switch / queue access could race with the kernel.

Also add a note: priority number equality (5) is allowed. Some people mistakenly require strictly greater. FreeRTOS docs allow equal.

Also possibly mention that if you want the highest interrupt priority available for FromISR use, use 5; but leave headroom. Recommend 6 for a UART.

Structure the answer:
1. Short answer: 5–15 (numerically ≥ 5, i.e., lower or equal priority).
2. Why: BASEPRI masking mechanism.
3. Table.
4. Exact call.
5. Under-the-hood: 0x60 register value, BASEPRI = 0x50.
6. Notes/gotchas.

Format: use headers, a table, code blocks. Keep it reasonably compact but thorough.
</thinking>

## Short answer

USART2 may use preemption priorities **5 through 15** (numerically ≥ 5, i.e. *logically* lower or equal priority). Priorities **0–4 are forbidden** for any interrupt that calls a FreeRTOS API.

```c
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);   /* 0 = sub-priority, ignored with NVIC_PRIORITYGROUP_4 */
```

## Why the boundary is at 5

The Cortex‑M4 FreeRTOS port uses **BASEPRI**, not PRIMASK, to enter critical sections. `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is compiled into:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( 5UL << (8UL - configPRIO_BITS) )  /* 5 << 4 = 0x50 */
```

`portENTER_CRITICAL()` writes `BASEPRI = 0x50`, which masks **all NVIC priorities numerically ≥ 0x50 (levels 5–15)** but leaves levels 0–4 running.

Consequences:

- **Levels 0–4 cannot be masked** by the kernel. If they called `xQueueSendFromISR()`, they could corrupt a queue/critical list while the kernel is mid-update (e.g. during a context switch or inside `prvCopyDataToQueue`). These levels must be reserved for genuinely time-critical, FreeRTOS-free ISRs.
- **Levels 5–15 are always masked** during kernel critical sections, so a `...FromISR()` call there is guaranteed exclusive access to kernel data structures.

| Preemption priority | Can call `xQueueSendFromISR()`? | Use for |
|---|---|---|
| 0–4 | **No** | Motor/pure HW ISRs, never touching the RTOS |
| **5** | Yes (highest allowed) | Lowest-latency RTOS-visible ISR |
| **6–15** | Yes | Peripherals such as USART2 |

Note that **5 itself is legal** — "equal to or numerically greater than" is the rule in the FreeRTOS docs; it's a common off-by-one mistake to require strictly greater.

## The exact call, and what it does

```c
/* NVIC_PRIORITYGROUP_4: 4 bits preemption, 0 bits subpriority — required by FreeRTOS */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

- `HAL_NVIC_SetPriority()` takes the **unshifted** value; the HAL shifts internally by `(8 − __NVIC_PRIO_BITS) = 4`, writing `6 << 4 = 0x60` into the NVIC register.
- The third argument **must be 0**: with `NVIC_PRIORITYGROUP_4` there are no subpriority bits, and the HAL `assert_param` rejects a non-zero value.
- If you bypass HAL and use CMSIS directly, you must pre-shift yourself:
  ```c
  NVIC_SetPriority(USART2_IRQn, 6UL << (8UL - __NVIC_PRIO_BITS));  /* 0x60 */
  ```

## Companion code in the ISR

```c
void USART2_IRQHandler(void)
{
  uint8_t byte;
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;

  if ((__HAL_UART_GET_FLAG(&huart2, UART_FLAG_RXNE) != RESET) &&
      (__HAL_UART_GET_IT_SOURCE(&huart2, UART_IT_RXNE) != RESET))
  {
    byte = (uint8_t)(huart2.Instance->DR & 0xFFU);

    /* Fail loudly if the NVIC priority is misconfigured (needs configASSERT enabled) */
    configASSERT(xQueueSendFromISR(xRxQueue, &byte, &xHigherPriorityTaskWoken) == pdPASS);
  }

  portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);
}
```

## Gotchas worth checking

1. **CubeMX defaults to priority 0** for generated peripheral IRQs. If you let CubeMX set USART2 to 0 and then call `xQueueSendFromISR()`, you get intermittent queue corruption or a `HardFault` — exactly the failure this rule prevents. CubeMX's FreeRTOS mode will flag/red-line it, but verify the generated `HAL_NVIC_SetPriority()` anyway.
2. **Use `NVIC_PRIORITYGROUP_4`** (`HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`). Subpriority bits don't protect you — BASEPRI only sees the preemption field, so subpriority is meaningless for FreeRTOS.
3. **PendSV and SysTick are kernel-owned** — keep them at the lowest priority (15) and don't raise them, otherwise the deferred context switch can be starved by, or race with, other ISRs.
4. The same 5–15 rule applies to `xSemaphoreGiveFromISR()`, `vTaskNotifyGiveFromISR()`, `xStreamBufferSendFromISR()`, etc. Anything in the `...FromISR` family requires priority ≥ 5.