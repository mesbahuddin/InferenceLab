<thinking>
The user asks about STM32F4 with FreeRTOS, configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5. Which NVIC preemption priority values may USART2 use, and why? Give exact HAL_NVIC_SetPriority() call.

Key points:
- STM32F4 has 4 priority bits implemented in the upper nibble (bits [7:4]), so priority values 0-15 as "raw" NVIC register values must be shifted left by 4 to fit in an 8-bit register: e.g. priority 5 → 0x50.
- FreeRTOS rules: interrupts that call FromISR() API must have a preemption priority numerically >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (i.e., lower or equal urgency). So USART2 must use preemption priority 5 through 15. Priorities 0-4 must NOT call any FreeRTOS FromISR functions.
- configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 means the highest (numerically lowest) interrupt priority from which FreeRTOS API can be called.
- Note: HAL_NVIC_SetPriority takes PreemptPriority parameter; HAL uses NVIC_PRIORITY_BASE macro which shifts by __NVIC_PRIO_BITS (4). So HAL_NVIC_SetPriority(USART2_IRQn, 5, 0) is correct — pass 5, not 0x50, because HAL shifts. But note: HAL's priority grouping is fixed at 4 bits preempt (PRIO_BITS = 4 → __HAL NVIC_PRIORITYGROUP_4 = all 4 bits preempt). Actually HAL sets NVIC_PRIORITYGROUP_0 by default unless configured; HAL_NVIC_SetPriority uses NVIC_PRIORITY_BASE which shifts left by (8 - __NVIC_PRIO_BITS) = 4. So passing 5 yields 0x50.

Also mention subpriority 0, and that configASSERT in CMSIS_FreeRTOS checks that priority is >= max syscall priority. Also note that if you use HAL with NVIC_PRIORITYGROUP_0 (0 bits preempt), then priority comparisons... but let's keep it simple. Actually worth a caveat: for correct behavior you should ensure NVIC priority grouping gives all bits to preemption (NVIC_PRIORITYGROUP_4), which HAL does by default? Let me recall: In stm32f4xx_hal.c, HAL_NVIC_SetPriority... The default priority grouping in HAL: HAL_Init() calls HAL_InitTick which calls HAL_NVIC_SetPriority(TICK_INT_IRQn, HAL_TICK_PRIORITY?, 0). In CubeMX-generated code, the group is set via HAL_NVIC_SetPriorityGrouping? Actually CMSIS's __HAL NVIC: HAL uses NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_0)? Let me think. In older HAL (F4 HAL v1.x), HAL_NVIC_SetPriority uses:

```c
uint32_t tmp = NVIC_PRIORITY_BASE(preemption_priority) | NVIC_PRIORITY_SUB(base_priority);
NVIC_SET_PRIORITY(IRQn, tmp);
```
Hmm, actually:
```c
static __INLINE uint32_t NVIC_PRIORITY_BASE(uint32_t priority)
{
  return ((priority << (__NVIC_PRIO_BITS)) & NVIC_PRIORITY_MASK);
}
```
Hmm, that's not quite right. Let me recall the actual stm32f4xx_hal.c code:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = HAL_NVIC_GetPriorityGrouping();
  ...
  /* Check the parameters */
  assert_param(IS_PRIORITY_GROUPING(prioritygroup));
  ...
  tmp = NVIC_PRIORITYGROUP... 
```
Actually in newer HAL versions:
```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = HAL_NVIC_GetPriorityGrouping();

  /* Check the parameters */
  assert_param(IS_NVIC_PRIORITY_GROUP(prioritygroup));

  if (prioritygroup == NVIC_PRIORITYGROUP_0)
  {
    /* Priority group 0 */
    PreemptPriority = 0U;
    SubPriority = (0xFFU << (8U - __NVIC_PRIO_BITS));
  }
  ...
  tmp = (SubPriority & (0xFFFFFFFFU >> (8U - __NVIC_PRIO_BITS)));
  tmp |= PreemptPriority << (8U - __NVIC_PRIO_BITS);  /* Set PreemptPriority */
  tmp |= NVIC_IT_LINE_ENABLE;
  NVIC_SET_PRIORITY((int32_t)IRQn, tmp);
```
Yes, that's roughly right. And HAL_NVIC_GetPriorityGrouping returns NVIC_PRIORITYGROUP_0 by default? In stm32f4xx_hal.c there's a static variable? Actually HAL_NVIC_SetPriorityGrouping calls NVIC_SetPriorityGrouping. Default SCB AIRCR PRIOGROUP after reset is 0 (all preempt bits, 0 sub bits) — actually reset value of PRIGROUP is 0, which means group... In ARM, AIRCR.PRIGROUP = 0 means all bits preempt priority, 0 bits subpriority. But NVIC_PRIORITYGROUP_0 in CMSIS = 3 (since it's the encoding where sub priority = all bits). Hmm, CMSIS defines NVIC_PRIORITYGROUP_0 = 3? Let's check: 

```
#define NVIC_PRIORITYGROUP_0            ((uint32_t)0x00000007)  /*!< 0 bits for pre-emption priority, 4 bits for subpriority */
#define NVIC_PRIORITYGROUP_1            ((uint32_t)0x00000006)
...
#define NVIC_PRIORITYGROUP_4            ((uint32_t)0x00000003)  /*!< 4 bits for pre-emption priority, 0 bits for subpriority */
```
Yes, CMSIS values are 7-0 → group4 = 3. Reset value of AIRCR PRIGROUP is 0 which corresponds to... PRIGROUP field is bits [8:0]... hmm actually AIRCR PRIGROUP is bits [10:8]. Reset value is 0 → meaning binary point at bit 7? With PRIGROUP=0, no bits for subpriority → 4 bits preempt in group sense. But CMSIS NVIC_SetPriorityGrouping(0) would write 7 → 0 sub bits... wait.

NVIC_SetPriorityGrouping(uint32_t bits) — CMSIS: 
```c
__STATIC_INLINE void NVIC_SetPriorityGrouping(uint32_t bits)
{
  SCB->AIRCR = (SCB->AIRCR & (~SCB_AIRCR_PRIGROUP_Msk)) | (SCB_AIRCR_VECTKEY | ((uint32_t)bits << SCB_AIRCR_PRIGROUP_Pos));
}
```
So it writes the group value directly. NVIC_PRIORITYGROUP_0 = 7 → PRIGROUP=7 → 0 preempt bits, 4 sub bits. NVIC_PRIORITYGROUP_4 = 3 → PRIGROUP=3 → 4 preempt bits, 0 sub bits. Good.

Reset PRIGROUP = 0 → that's an odd group... PRIGROUP=0 means LSB of the priority byte is... Actually the PRIGROUP field encodes the position of the binary point. PRIGROUP=0 → all implemented bits are preempt, no sub (this is equivalent to group 4 in the CMSIS naming? no). Hmm. With 4 implemented bits (bits [7:4]) and PRIGROUP=0, the binary point is at the LSB of the byte → no bits for subpriority → all 4 bits preempt. So effectively reset = 4 preempt bits, 0 sub bits = same as NVIC_PRIORITYGROUP_4 in terms of the resulting priority encoding, even though the numeric PRIGROUP value differs. Interesting nuance. But HAL_NVIC_GetPriorityGrouping() reads SCB->AIRCR and returns... In F4 HAL, there's:

```c
uint32_t HAL_NVIC_GetPriorityGrouping(void)
{
  return (SCB->AIRCR & SCB_AIRCR_PRIGROUP_Msk);
}
```
Hmm, then if HAL_NVIC_SetPriority checks `if (prioritygroup == NVIC_PRIORITYGROUP_0)` and prioritygroup read is raw 0, then it's not equal to 7 so no forced group-0 behavior. Fine.

Anyway, for the answer I shouldn't go too deep, but a brief note about HAL grouping: CubeMX sets NVIC_PRIORITYGROUP_4 typically (HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4) isn't always generated... actually CubeMX does generate HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4) in some versions). I'll mention it as a caveat briefly.

The answer structure:

1. The two-priority-rule: FreeRTOS kernel objects protected by critical sections — interrupts that call FromISR API must have numerically ≥ configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY.

2. configPRIO_BITS = 4 → 16 levels, 0 = highest urgency, 15 = lowest.

3. Legal values for USART2: preemption priority 5..15 (i.e., 5,6,...,15). 0-4 forbidden because they can preempt the kernel's critical sections / SysTick-based masking — actually because interrupts with priority higher (numerically lower) than max syscall priority cannot be masked by the kernel, so they can break kernel data structures.

Note: configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 typically is set so that things like SysTick or higher-priority interrupts remain non-FreeRTOS. FreeRTOS requires configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << (8 - 4) = 0x50.

4. Practical recommendation: choose something like 6-10, keep SysTick at 15 (lowest) or per configSYSTICK_CLOCK... Actually FreeRTOS on Cortex-M sets SysTick priority to configKERNEL_INTERRUPT_PRIORITY which should be the lowest priority (15 → 0xF0) so that all FreeRTOS API calls from interrupts... wait. Actually FreeRTOS sets SysTick and PendSV to configKERNEL_INTERRUPT_PRIORITY = configMAX_SYSCALL_INTERRUPT_PRIORITY (0x50) by default in most ports? Let's recall: In FreeRTOSConfig.h for Cortex-M:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )
#define configKERNEL_INTERRUPT_PRIORITY configMAX_SYSCALL_INTERRUPT_PRIORITY
```
Hmm, in the CMSIS-RTOS FreeRTOS port for Cortex-M (FreeRTOS/Source/portable/GCC/ARM_CM4F/portmacro.h), xPortSetInterruptHandler? In FreeRTOS's ARM_CM3/CM4F port, SysTick and PendSV priority are set in xPortStartScheduler via xPortSetInterruptHandler? Actually in port.c: `configKERNEL_INTERRUPT_PRIORITY` used in vPortSetupTimerInterrupt: 
```c
Uls32 ulResult = ulSetInterruptHandler? 
```
Hmm, in ARM_CM4F port.c vPortSetupTimerInterrupt:
```c
    /* Set the SysTick reload value... */
    ...
    /* Configure the SysTick to have the required priority */
```
Actually the standard FreeRTOSConfig for CM4F has:
```c
#define configKERNEL_INTERRUPT_PRIORITY 	( 255 << ( 8 - configPRIO_BITS ) )  // ??? 
```
Hmm, historically in FreeRTOS's CM3 port: `#define configKERNEL_INTERRUPT_PRIORITY ( 255 << ( 8 - configPRIO_BITS ) )` — that's for the kernel to be lowest priority (255 → shifted, all bits set). Actually I recall in older FreeRTOS (pre-2016?), configKERNEL_INTERRUPT_PRIORITY was defined as 255 << (8 - portPRIO_BITS) meaning lowest. Then later it changed to configMAX_SYSCALL_INTERRUPT_PRIORITY. Hmm.

Let me recall FreeRTOS V10 config: In FreeRTOSConfig.h samples for Cortex-M:
```c
/* Set the priority of the kernel interrupts... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY )
#define configKERNEL_INTERRUPT_PRIORITY ( configMAX_SYSCALL_INTERRUPT_PRIORITY )
```
Hmm, in FreeRTOS-Kernel/portable/RVDS/ARM_CM3/portmacro.h there's `#define configMAX_SYSCALL_INTERRUPT_PRIORITY`? Actually FreeRTOS-Kernel defines in FreeRTOS.h:

```c
#if( configMAX_SYSCALL_INTERRUPT_PRIORITY ... )
```
Hmm. Let me think about ARM_CM4F port.c:
```c
void vPortSetupTimerInterrupt( void )
{
    ...
    /* Setup SysTick Timer... */
    ulTimerReloadValue = ...
    ...
    /* Check the sys tick priority is set */
}
```
And in port.c:
```c
static void vPortEnableInterrupts...
```
Hmm, actually in FreeRTOS-Kernel ARM_CM4F port.c, xPortStartScheduler calls:
```c
        /* Setup the SysTick timer to generate the tick interrupt. */
        xPortSetInterruptHandler? no
```
It calls `vPortSetupTimerInterrupt()` and `vPortEnterCritical`? And the priorities of PendSV/SysTick are set by the application in FreeRTOSConfig.h? In the ARM_CM4F port, there's:
```c
    /* Set the PendSV and SysTick interrupts to the lowest priority... */
```
Hmm. I recall in portmacro.h for ARM_CM4F:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY? 
```
Not needed. There's also in the FreeRTOS-Kernel ARM_CM4F port.c:

```c
    /* Start the scheduler by kicking the scheduler... */
```
And in FreeRTOS's SystemStartup? Actually the typical CMSIS-RTOS v1 FreeRTOS for STM32 has port.c with:
```c
    /* Configure the SysTick and PendSV interrupts to the lowest priority */
    ...
```
I don't need to be exact. I'll say: SysTick and PendSV are set to configKERNEL_INTERRUPT_PRIORITY (typically equal to configMAX_SYSCALL_INTERRUPT_PRIORITY, or the lowest, depending on the port/version) — better to avoid asserting. I could phrase: "SysTick/PendSV priorities are managed by the port (configKERNEL_INTERRUPT_PRIORITY) — don't touch them."

Safer: mention that configMAX_SYSCALL_INTERRUPT_PRIORITY (= 5 << 4 = 0x50) is what the kernel programs into BASEPRI, and that SysTick/PendSV are set by the port.

5. Exact call: `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);` — HAL shifts by 4 internally (NVIC priority base), giving 0x50 in the register. Also `HAL_NVIC_EnableIRQ(USART2_IRQn);`. Note: pass 5, not 0x50 or 80. If you write bare CMSIS: `NVIC_SetPriority(USART2_IRQn, 5 << 4);` i.e. 0x50.

Also mention configASSERT in CMSIS OS: FreeRTOS's xQueueSendFromISR asserts if __get_BASEPRI() < portMAX... Actually FreeRTOS defines:
```c
BaseType_t xQueueGenericSendFromISR(...)
{
    UBaseType_t uxSavedInterruptStatus;
    configASSERT( xQueue );
    uxSavedInterruptStatus = portSET_INTERRUPT_MASK_FROM_ISR();
```
and `portSET_INTERRUPT_MASK_FROM_ISR()` calls `vPortValidateInterruptPriority()` which asserts:
```c
static void vPortValidateInterruptPriority( void )
{
uint32_t ulCurrentInterrupt;
uint8_t ucCurrentPriority;
ulCurrentInterrupt = xPortGetCoreID?... 
    ulCurrentInterrupt = xvPortGetInterruptNumber();
    configASSERT( ulCurrentInterrupt <= ( uint32_t ) portNOMAX_SYSCALL... );
    configASSERT( ulCurrentInterrupt >= portFIRST_USER_INTERRUPT_NUMBER );
    ucCurrentPriority = ucPortGetPriority? 
    configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
```
So the assert enforces current priority ≥ configMAX_SYSCALL_INTERRUPT_PRIORITY (as raw register value comparison). Good to mention that configASSERT will catch violations if enabled.

Also mention: subpriority is irrelevant to FreeRTOS but must be 0 (or at least HAL requires SubPriority < 1 << (4 - preempt bits grouping)). With group 4, subpriority must be 0.

Also note: STM32F4's HAL NVIC priority grouping: HAL default is priority group 4 (all 4 bits preempt) in CubeMX-generated code. If grouping is set to 0 (all sub), then HAL_NVIC_SetPriority(USART2_IRQn, 5, 0) would force PreemptPriority=0 → priority 0x00 → illegal for FromISR calls. That's a good caveat: ensure NVIC_PRIORITYGROUP_4. Actually with HAL, if grouping is NVIC_PRIORITYGROUP_0, HAL sets PreemptPriority=0 and SubPriority = 0xFF << 4 = 0xF0. So the preempt priority is 0 → illegal. So worth warning: use NVIC_PRIORITYGROUP_4 (which is what CubeMX's HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4) sets) or just don't call HAL_NVIC_SetPriorityGrouping at all (reset default is all-preempt). Hmm, careful: is that right? With PRIGROUP reset value 0 → binary point at the LSB → 0 bits for subpriority, 4 bits preempt. Yes. But some CubeMX configs generate `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);` in SystemClock_Config? Actually I don't think CubeMX generates that for F4 HAL by default; it might. In many F4 CubeMX projects, SystemClock_Config includes HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)? Hmm, I believe some HAL versions of HAL_Init() don't set grouping. Let me not assert strongly; I'll say "make sure grouping gives all 4 bits to preemption (NVIC_PRIORITYGROUP_4); if grouping is set to give bits to subpriority, HAL will zero the preemption field and break the rule."

Also mention the practical constraint that DMA/other interrupts... not needed.

Also mention: which values are "may use": 5–15 inclusive. Also mention that FreeRTOS also has a rule: you should never raise priority above; and also that interrupt handlers calling FromISR must not be higher priority than kernel — also all such interrupts must not use HAL functions that... Also mention that since only 4 bits, the values map to register 0x50–0xF0.

Let me also mention the "why" thoroughly:
- FreeRTOS on Cortex-M uses BASEPRI masking: when a critical section is entered or a kernel API is called, it sets BASEPRI to configMAX_SYSCALL_INTERRUPT_PRIORITY = 5<<4 = 0x50, which masks all interrupts with priority numerically ≥ 5 (lower/equal urgency). Interrupts with priority 0–4 (numerically higher urgency) are NOT masked, so they can fire in the middle of a kernel critical section and corrupt lists/queues, and their FromISR calls can deadlock/behave nondeterministically (e.g. yield/pendsv handling, portNVIC_INT_CTRL_REG).
- Hence the rule: interrupts that call FreeRTOS API must have preemption priority numerically ≥ configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5.

Also: USART2 itself may be at any priority if it never calls FreeRTOS API (e.g., pure ring buffer, flag polling from a task). But given the question states it calls xQueueSendFromISR, it must be 5–15.

Also mention: keep some headroom; e.g. use 6 or 7 rather than 5, so that... Actually 5 is fine. Common practice: assign 5..15 to "FreeRTOS-safe" interrupts and 0..4 to hard-real-time ones.

Also note: FreeRTOS's `configASSERT` in queue... plus mention that FreeRTOS also requires that FromISR calls happen at priority ≥ max syscall, and that you must check xHigherPriorityTaskWoken and portYIELD_FROM_ISR.

Also note the STM32F4 HAL requires priority value < 16 and subpriority 0.

Let me write the answer with a short summary table maybe. Include code snippet with full setup:

```c
/* USART2 must be at or below (numerically >=) the kernel's max-syscall priority */
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0);   /* preemption 6 -> register value 0x60 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

And the ISR:
```c
void USART2_IRQHandler(void)
{
  BaseType_t xHigherPriorityTaskWoken = pdFALSE;
  ...
  xQueueSendFromISR(xQueue, &byte, &xHigherPriorityTaskWoken);
  portEND_SWITCHING_ISR(xHigherPriorityTaskWoken); // or portYIELD_FROM_ISR
}
```
Note: HAL_UART_IRQHandler would be used normally; but if using raw register handling for ISR latency, fine. Might mention if using HAL_UART_Receive_IT with the HAL handler, same rule applies.

Also mention FreeRTOSConfig.h:
```c
#define configPRIO_BITS 4
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY 15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)) /* 0x50 */
#define configKERNEL_INTERRUPT_PRIORITY (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS))
```

Also mention priority range table:
| Preemption priority (what you pass to HAL) | Register value | Can call FromISR API? |
| 0–4 | 0x00–0x40 | No |
| 5–15 | 0x50–0xF0 | Yes |

I'll keep the answer organized with headings and be reasonably concise but complete. Include the "why" (BASEPRI masking) with detail.

One more nuance: "0 is the highest priority" — in NVIC, lower number = higher urgency. And note that "preemption priority" is distinct from "subpriority"; HAL_NVIC_SetPriority's first arg is preemption priority when grouping is all-preempt.

Also, a subtlety: FreeRTOS's `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` must be ≥ 1 (can't be 0) — and the value 5 means levels 0–4 reserved for non-FreeRTOS interrupts.

Write the answer.
</thinking>

## Short answer

USART2 may use **preemption priority 5, 6, 7, … 15** (never 0–4).

```c
/* FreeRTOS-safe interrupt: priority must be numerically >= 5 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* preemption 5, sub 0 -> register value 0x50 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

(If you write CMSIS directly instead of HAL: `NVIC_SetPriority(USART2_IRQn, 5 << 4);` → `0x50`.)

Note that you pass **5**, not `0x50` / `80` — `HAL_NVIC_SetPriority()` shifts internally by `(8 - __NVIC_PRIO_BITS)`, i.e. by 4 on the F4.

---

## Why 5–15 and not 0–4

**1. Two things must line up on the F4.** With `configPRIO_BITS = 4`, the implemented priority field is the upper nibble of the 8-bit priority register, so there are 16 levels: `0x00` (highest urgency) … `0xF0` (lowest). FreeRTOS's `configLIBRARY_*` constants are expressed in "library units" (0–15) and the kernel converts them:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY \
    ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )  /* 5 << 4 = 0x50 */
```

**2. The kernel masks interrupts with BASEPRI, not by disabling them.** On entry to a critical section (and inside every `xxxFromISR()` call) the port writes `0x50` into `BASEPRI_MAX`. That masks *all* interrupts whose priority number is **≥ 5** (i.e. less urgent). Interrupts numbered **0–4 are still allowed to fire** while the kernel is inside a critical section.

**3. Therefore anything at 0–4 that calls a FreeRTOS API is unsafe:** it can preempt `xQueueSendFromISR()` halfway through updating a queue's head/tail pointers or a delayed list, corrupting kernel data structures; it can also break the PendSV/yield handshake (`portNVIC_INT_CTRL`), giving deadlocks or scheduler corruption that only shows up under load.

**4. The rule FreeRTOS states explicitly:** *interrupts that call FreeRTOS API functions must have a preemption priority numerically greater than or equal to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`.* With it set to 5, that leaves 0–4 free for hard-real-time interrupts that never touch the kernel.

If `configASSERT()` is enabled, the port's `vPortValidateInterruptPriority()` will trip an assertion in `xQueueSendFromISR()` when the current NVIC priority is below the max-syscall priority — so a misconfigured priority shows up immediately in debug, not just in production.

| Preemption priority (HAL arg) | Register value | May call `xQueueSendFromISR()`? |
|---|---|---|
| 0–4 | 0x00–0x40 | **No** (not masked by BASEPRI) |
| 5–15 | 0x50–0xF0 | Yes |

---

## Practical notes

- **Pick a value inside 5–15 deliberately**, not by accident. E.g. SysTick/PendSV are handled by the port (`configKERNEL_INTERRUPT_PRIORITY`), and I usually leave 5–7 for the kernel/time-critical comms and 8–15 for peripheral noise. Don't set anything to 0–4 "just to make it snappier".
- **Subpriority = 0.** Ensure the NVIC grouping gives all four bits to preemption (`HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);`, which CubeMX emits in many F4 projects). If the grouping instead gives bits to subpriority, HAL forces the preemption field to 0 for group 0, silently putting you at priority 0x00 — illegal for a FromISR caller.
- **The handler shape matters too:**

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint8_t byte;

    if ((USART2->SR & USART_SR_RXNE) != RESET) {
        byte = (uint8_t)(USART2->DR & 0xFFU);
        xQueueSendFromISR(xRxQueue, &byte, &xHigherPriorityTaskWoken);
    }
    portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);  /* or portYIELD_FROM_ISR */
}
```

- If USART2 later needs to run at priority 0–4 (e.g. for minimal latency), it must be converted to a "non-FreeRTOS" interrupt: write to a lock-free ring buffer in the ISR and have a task (or a lower-priority interrupt) do the queueing.