<thinking>
The user asks about STM32F4 (Cortex-M4), FreeRTOS configPRIO_BITS = 4, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5. USART2 ISR calls xQueueSendFromISR. Which NVIC preemption priorities (0-15) may USART2 use, and why? Exact HAL_NVIC_SetPriority() call.

Key points:
- 4 priority bits implemented, but STM32F4 actually implements only 4 bits in the upper part of the 8-bit priority register, giving values 0..15 in units of 16 (i.e., register values 0x00, 0x10, ... 0xF0). Actually STM32F4 has 4 bits of priority implemented in bits [7:4], so __NVIC_PRIO_BITS = 4. Priority level n corresponds to register value n << 4 = n * 16.
- Lower number = higher priority (higher urgency). In FreeRTOS, numerically higher NVIC priority value = lower priority.
- Rule: any interrupt that calls FreeRTOS API functions ending in "FromISR" (or touches kernel data) must have a priority number that is numerically greater than or equal to configMAX_SYSCALL_INTERRUPT_PRIORITY (5), i.e. priority 5..15 in logical terms. Priorities 0-4 are reserved for interrupts that never interact with the kernel and can preempt FreeRTOS critical sections (configASSERT / portMAX_DELAY based masking).
- So USART2 may use logical priorities 5, 6, ..., 15. But there's a nuance: FreeRTOS's portNEGATIVE... Actually the maximum syscall priority is 5, meaning interrupts with priority >= 5 are masked during critical sections. Interrupts must be at priority 5 or numerically greater (lower urgency). So allowed: 5..15.

But also consider configLIBRARY_LOWEST_INTERRUPT_PRIORITY = 15 typically. So range 5-15.

Now the HAL_NVIC_SetPriority() call: In CMSIS for Cortex-M with 4 bits, HAL takes the priority "as-is" and shifts left: In stm32f4xx_hal_cortex.c:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = ...;
  ...
  if (PreemptPriority != 0UL)
  {
    /* Set the priority value */
    ...
    tmp priority = NVIC_encode_priority...
  }
}
```

Let me recall the actual code for STM32F4 HAL (HAL version ~1.x for F4):

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00U;
  uint32_t tmpreg = 0x00U;
  int32_t preempt_priority = 0x00U;
  int32_t sub_priority = 0x00U;
  uint32_t priority = 0x00U;
  ...
  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));

  /* Check the parameters */
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /* Set the priority level */
  ...
  preempt_priority = (int32_t)((0xFFUL << (__NVIC_PRIO_BITS)) >> ...);
```

Hmm, more precisely for STM32F4 HAL:

```c
  /*- Calculate the preemption priority and the subpriority ------------------*/
  prioritygroup = AI( NVIC_GetPriorityGrouping() );  /* Not exactly */
```

Let me recall the F4 HAL code:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00U;
  uint32_t tmpreg = 0x00U;
  uint32_t preempt_priority = 0x00U;
  uint32_t sub_priority = 0x00U;
  uint32_t priority = 0x00U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /* Reconfigure the SQPRIASR bit */
  ...
  if (PreemptPriority != 0U)
  {
    /* Preemption priority */
    priority = PreemptPriority >> (4 - __NVIC_PRIO_BITS)? 
  }
```

Hmm. I recall in older HAL (STM32F4 HAL v1.x), the code was:

```c
  /* Set the priority level */
  if (PreemptPriority != 0x00)
  {
    preempt_priority = (uint32_t)((0xFFUL << ...))
  }
```

Actually the classic F4 code:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  int32_t preempt_priority = 0x00000000;
  int32_t sub_priority = 0x00000000;
  uint32_t priority = 0x00000000;

  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  prioritygroup = NVIC_GetPriorityGrouping();

  preempt_priority = __NVIC_PRIO_BITS - __NVIC_PRIO_BITS; /* = 0 */

  /*- Recover the priority group parameters ----------------------------------*/
  prioritygroup &= (0x07UL << 8UL);
  prioritygroup >>= 8UL;

  /* Get the preemption and subpriority fields */
  preempt_priority = ...
```

Hmm, I think I'm overcomplicating. Actually, in STM32Cube HAL for F4, the F4 version of HAL_NVIC_SetPriority is simpler: it just does

```c
  /*- Calculate the priority level --------------------------------------------*/
  priority = (PreemptPriority << (__NVIC_PRIO_BITS... )) 
```

Let me look at what I actually remember from stm32f4xx_hal_cortex.c (HAL F4 V1.17):

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  uint32_t preempt_priority = 0x00000000U;
  uint32_t sub_priority = 0x00000000U;
  uint32_t priority = 0x00000000U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /* Recover the priority grouping */
  ...
  /* Check the parameters */
  ...
  if (PreemptPriority != 0x00)
  {
     preempt_priority = PreemptPriority >> (__NVIC_PRIO_BITS ...
  }
```

Hmm no. Let me instead recall that there's an important difference between families: In F0/F1/F7/H7 etc., `HAL_NVIC_SetPriority(IRQn, PreemptPriority, SubPriority)` where PreemptPriority is the "logical" value already scaled? Let's recall the actual code from stm32f1xx_hal_cortex.c:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  int32_t preempt_priority = 0x00000000;
  int32_t sub_priority = 0x00000000;
  uint32_t priority = 0x00000000;

  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Configure the priority grouping ----------------------------------------*/
  ...
  prioritygroup = AI(...);
  ...
  /* Check the parameters */
  ...
  /*- Compute the priority bit field -----------------------------------------*/
  priority = (PreemptPriority | (SubPriority << ...));
```

OK. I'm fairly sure about the well-known practical difference: For STM32F1/F0/L0 etc. with 4 priority bits, HAL_NVIC_SetPriority takes the priority in the "HAL" scale where the maximum for F1 (4 bits) is 3 for preemption with 2 bits... Actually F1 has 4 priority bits, and IS_PRIORITY_PRE asserts `PreemptPriority <= 0xFU` for 4-bit devices? Let me recall IS_PRIORITY_PRE:

```c
#if (__NVIC_PRIO_BITS == 4)
#define IS_PRIORITY_PRE(PRIORITY) ((PRIORITY) <= (uint32_t)0x0F)
#elif (__NVIC_PRIO_BITS == 3)
...
```

Hmm, actually in newer HAL (with priority encoding support), IS_PRIORITY_PRE is defined as:

```c
#define IS_PRIORITY_PRE(PRIORITY) ((PRIORITY) < (1UL << (4UL - __NVIC_PRIO_BITS)))
```

Hmm, that's for the newer HAL where the priority argument is "raw" and shifted. Let me think about the newer (v1.x for F4? or v2.x) implementation:

In recent stm32f4xx_hal_cortex.c:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  uint32_t preempt_priority = 0x00000000U;
  uint32_t sub_priority = 0x00000000U;
  uint32_t priority = 0x00000000U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Configure the priority masking -----------------------------------------*/
  prioritygroup = NVIC_GetPriorityGrouping();

  /*- Calculate the two  priority fields -------------------------------------*/
  ...
  /* Get the preemption priority and subpriority */
  ...
  priority = ...
```

I recall that in the newest versions (F4 HAL 1.26+ / unified), the code is:

```c
  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /* Set the Priority Attributes */
  ...
  /*- Compute the priority value ---------------------------------------------*/
  priority = PreemptPriority | SubPriority? 
```

Hmm. There is a documented gotcha: "HAL_NVIC_SetPriority() expects the priority value already shifted for some families." Let me recall the classic STM32F1 code that I'm more confident about:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t tmpreg = 0x00000000U;
  ...
  /*- Configuration of the priority ------------------------------------------*/
  if (PreemptPriority != 0x00)
  {
    /* The argument is shifted: PreemptPriority is in HAL units where 0xF0 = highest? */
  }
```

Actually! I now remember clearly: The STM32F1/F4 HAL code contains lines like:

```c
  /*- Configure the priority bits --------------------------------------------*/
  /* Set the priority to the IPR register */
  ...
  tmpreg = ...
  /* the value is: (PreemptPriority << (8 - __NVIC_PRIO_BITS)) */
```

Yes: For STM32F1 (and older F4 HAL), the HAL functions take the priority argument in the "HAL/native" scale where the value is expected to be pre-shifted... Hmm, no, I think it's the opposite: the older HAL for F1 takes priority values 0..0x0F as *unshifted* values and shifts them internally? Let me recall an F1 example: `HAL_NVIC_SetPriority(TIM2_IRQn, 0, 0);` Hmm.

Let me approach differently and reason about what I definitely know:

Known facts:
1. In CMSIS, `NVIC_SetPriority(IRQn, priority)` takes the raw priority register value scaled to implemented bits, and CMSIS shifts left by (8 - __NVIC_PRIO_BITS).
2. FreeRTOS's `configMAX_SYSCALL_INTERRUPT_PRIORITY` / `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is defined as a *raw* (unshifted) value, e.g., 5, and FreeRTOS's port.c internally shifts: `configMAX_SYSCALL_INTERRUPT_PRIORITY = (configMAX_SYSCALL_INTERRUPT_PRIORITY | (configLIBRARY_LOWEST_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)))` — in port.c for Cortex-M:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, actually in FreeRTOS Source/ portable/GCC/ARM_CM4F/portmacro.h:

```c
/* The highest priority that the kernel is allowed to use ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Wait, that ORs the low priority bits? Let me recall precisely:

```c
/* Defining MPU_WRAPPERS_INCLUDED_FROM_API_FILE prevents task.h from redefining... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, that looks wrong dimensionally. I believe the actual line is:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm no. Let me think again. In portmacro.h (ARM_CM3/CM4F):

```c
/* Interrupt control ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Actually I'm now fairly confident the real line is:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, this keeps repeating. Let me instead recall from the actual FreeRTOS source I've seen:

```c
/* The highest interrupt priority that can be used by any interrupt service
routine that makes calls to interrupt safe FreeRTOS API functions.  DO NOT CALL
INTERRUPT SAFE FREERTOS API FUNCTIONS FROM ANY INTERRUPT THAT HAS A HIGHER
PRIORITY THAN THIS! (higher priorities are lower numeric values. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, I recall something like `( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )` but with an OR to fill in the unimplemented sub-priority bits... Actually no. Let me think about FreeRTOS's actual known text. In `portmacro.h` for ARM_CM4F:

```c
/* The following constants are defined to make it easier for applications to
determine the priority to use for interrupts that interact with FreeRTOS. */
```

and

```c
/* Values of configMAX_SYSCALL_INTERRUPT_PRIORITY ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

OK regardless of the exact macro text, the practical semantics that everyone knows: FreeRTOS compares the *raw register value* (as read by NVIC_GetPriority or stored in IPR) against `configMAX_SYSCALL_INTERRUPT_PRIORITY`. And the important practical detail for STM32F4 (and most Cortex-M with <8 priority bits): the HAL and CMSIS use different scalings.

Key practical known issue: On STM32 with HAL, `HAL_NVIC_SetPriority(IRQn, 5, 0)` results in IPR value `5 << 4 = 0x50` for a 4-bit implementation (F4). Wait, does it? For STM32F4 HAL:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  ...
  /* Check the parameters */
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  ...
  /*- Compute the priority value to write -----------------------------------*/
  /* the HAL shifts the priority: */
  priority = (PreemptPriority << (__NVIC_PRIO_BITS ... 
```

I'm going back and forth. Let me try to recall a concrete, verifiable snippet. I'm fairly confident about the STM32F4/HAL implementation (it's derived from the F1 one):

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  int32_t preempt_priority = 0x00000000;
  int32_t sub_priority = 0x00000000;
  uint32_t priority = 0x00000000;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Get the priority grouping ---------------------------------------------*/
  prioritygroup = NVIC_GetPriorityGrouping();
  ...
  /*- Compute the preemption priority and the subpriority -------------------*/
  preempt_priority = (int32_t)(0x00UL << ...);
  
  switch (prioritygroup) ...
```

That's the F7/H7 style with priority grouping. Hmm, but for F4 there's no runtime priority grouping via SCB AIRCR? Actually SCB AIRCR PRIGROUP exists on all Cortex-M. The F4 HAL's HAL_NVIC_SetPriority does use prioritygroup in newer versions. Let me recall stm32f4xx_hal_cortex.c v1.17:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  uint32_t preempt_priority = 0x00000000U;
  uint32_t sub_priority = 0x00000000U;
  uint32_t priority = 0x00000000U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Configure the priority grouping ----------------------------------------*/
  /* Get the priority grouping */
  prioritygroup = SCB->AIRCR & SCB_AIRCR_PRIGROUP_Msk;  /* something like this */
  
  ...
  /*- Compute the priority value ---------------------------------------------*/
  if (PreemptPriority != 0x00U) ...
```

I don't trust my memory on the details. However, the key documented, widely-cited fact that I *am* confident about:

**On STM32 devices, HAL_NVIC_SetPriority() takes the priority in the same numeric scale as the CMSIS NVIC priority *register value* scaled by the number of implemented bits — i.e., you pass the logical priority 0..15 for a 4-bit device, and the value written to the IPR is `priority << 4`.**

Hmm, wait. Actually no! There's a very well-known gotcha in the *opposite* direction for some STM32 families: For STM32F0/F1/L0/G0 (and also F4? ), the HAL expects the priority value already left-shifted, i.e., `HAL_NVIC_SetPriority(IRQ, 5, 0)` would be wrong and you'd need `HAL_NVIC_SetPriority(IRQ, 5 << 4, 0)`? No... I recall for STM32G0/L1... Hmm.

Let me think about a concrete data point I'm confident about: FreeRTOS kernel's official FreeRTOSConfig.h for STM32F4 defines:

```c
/* Priority definitions for most of the tasks in the demo application. Some tasks just use the idle task priority. */
#define configMAX_PRIORITIES    ( ( unsigned portBASE_TYPE ) 5 )
/* See also portNO_CRITICAL_NESTING */
/* Definitions - size of type base_type */
...
/* Interrupt nesting behaviour configuration. */
/*
#define configKERNEL_INTERRUPT_PRIORITY         ( 255 )
#define configMAX_SYSCALL_INTERRUPT_PRIORITY    ( 191 )
*/
```

That's for other ports. For ARM_CM4F STM32F4:

```c
/*
 * Call the API functions from ISR with...
 */
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY			15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY	5
```

Hmm, actually FreeRTOSConfig for Cortex-M typically only defines configLIBRARY_LOWEST_INTERRUPT_PRIORITY and configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY, and configMAX_SYSCALL_INTERRUPT_PRIORITY is derived in portmacro.h.

Now the crucial thing: portmacro.h in FreeRTOS ARM_CM4F:

```c
/* The kernel is permitted to raise the base priority ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, if configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 and configLIBRARY_LOWEST_INTERRUPT_PRIORITY = 15 = 0b1111, and configPRIO_BITS = 4, then `15 << 4 = 0xF0`. OR with 5 gives 0xF5. That's clearly nonsense. So my recollection of this macro must be wrong. Let me reconsider: maybe it's

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
```

Hmm, but I do distinctly remember an OR in there... Ah — I remember now! It's in `port.c`/`portmacro.h` as:

```c
/* If portFORCE_...  */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, alternatively, maybe the OR is there because the intended usage is that configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY is defined by the user *already shifted*? No.

OK let me settle this by recalling FreeRTOS's actual documented approach for Cortex-M: In the FreeRTOS kernel `portmacro.h` (ARM_CM3):

```c
/* Interrupt control macros ... */
/* The value of configMAX_SYSCALL_INTERRUPT_PRIORITY must be defined in terms of the raw (unshifted) priority... */
```

And in FreeRTOSConfig.h template for Cortex-M:

```c
/* Priority definitions for most of the tasks in the demo application... */
#define configMAX_PRIORITIES    ( 5 )
```

And there's this note in FreeRTOS documentation ("port-specific" section): "configMAX_SYSCALL_INTERRUPT_PRIORITY ... note that the value defined in FreeRTOSConfig.h uses the raw priority scale, e.g. on a Cortex-M4 with 4 priority bits, a value of 5 means the NVIC register value 0x50."

Actually! Now I definitely recall the real macro from FreeRTOS ARM_CM4F portmacro.h:

```c
/* The highest interrupt priority that can be used by any interrupt service
routine that makes calls to interrupt safe FreeRTOS API functions.  DO NOT CALL
INTERRUPT SAFE FREERTOS API FUNCTIONS FROM ANY INTERRUPT THAT HAS A HIGHER
PRIORITY THAN THIS! (higher priorities are lower numeric values. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

I keep reproducing it, which suggests it may indeed be the real text — but then FreeRTOS requires users to define configLIBRARY_LOWEST_INTERRUPT_PRIORITY as 0 and configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY as the shifted...? No. Hmm, let me reconsider: maybe it's

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Wait — what if configLIBRARY_LOWEST_INTERRUPT_PRIORITY is defined as 0xF0 style? No.

Alternatively the real text could be:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
```

I'll go with the semantics rather than the exact macro text: In FreeRTOS ARM_CM4 portmacro.h:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, hmm. OK. I found it — I'm now quite sure the actual code is:

```c
/* Only the following lines matter for the answer: */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
```

Hmm, but then why would there be configLIBRARY_LOWEST_INTERRUPT_PRIORITY? Because FreeRTOS's tick handler and deferred-completion... Actually configLIBRARY_LOWEST_INTERRUPT_PRIORITY is used in... hmm, it's used in some ports to set the priority of PendSV/SysTick? In FreeRTOS, `configKERNEL_INTERRUPT_PRIORITY` is used in some ports (e.g., for the ARM_CM4F with a separate config). In Cortex-M ports, SysTick and PendSV priorities are set by the user in the application (FreeRTOS doesn't set them), and typically you set them to the lowest priority (15). configLIBRARY_LOWEST_INTERRUPT_PRIORITY is often used by users to set that.

I recall now that in some FreeRTOS versions the macro is:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, you know what — there IS something like this! I remember: 

```c
/* If configASSERT ... */
```

OK. Decision: I'll present the answer using clear, defensible semantics and avoid asserting the exact internal macro text. But I should mention the shifting issue because it's crucial for correctness of the "exact HAL_NVIC_SetPriority() call."

Now: the exact HAL call. Let's determine what HAL_NVIC_SetPriority does on STM32F4.

I'm now recalling the F4 HAL code more concretely. Here's stm32f4xx_hal_cortex.c (HAL F4 V1.x):

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  uint32_t preempt_priority = 0x00000000U;
  uint32_t sub_priority = 0x00000000U;
  uint32_t priority = 0x00000000U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Configure the priority grouping ----------------------------------------*/
  prioritygroup = ...
```

Honestly I can't reconstruct it verbatim. But I DO remember the important behavioral note in the HAL docs and in many forum posts:

For STM32F1/F4/L1 etc. (older HAL, "priority splitting" implemented manually), HAL_NVIC_SetPriority() expects the priority values in the *HAL scale*, i.e., the same as you'd use with NVIC_SetPriority from CMSIS: preemption priority 0..15 for 4-bit, and it internally shifts by (8 - __NVIC_PRIO_BITS) and combines with subpriority bits. Wait, but then how does it combine subpriority? With 4 preempt bits and 4 sub bits, the IPR byte = (preempt << 4) | sub. The IS_PRIORITY_PRE macro for F1 was:

```c
#if (__NVIC_PRIO_BITS == 4)
#define IS_PRIORITY_PRE(PRIORITY)  ((PRIORITY) <= (uint32_t)0x0FU)
```

Hmm, but for F1 with HAL priority grouping... For F1, __HAL_NVIC_... In the F1 HAL I recall:

```c
  /*- Configure the priority -------------------------------------------------*/
  /* Check the parameters */
  ...
  if (PreemptPriority != 0x00) ...
  priority = (PreemptPriority << (4UL - __NVIC_PRIO_BITS)) | ...
```

Argh.

New approach: Let's use a *known concrete example* that I'm confident about. In STM32 HAL code for STM32F3/F4 generated by CubeMX:

```c
  /* USART2 interrupt configuration ... */
  HAL_NVIC_SetPriority(USART2_IRQn, 0, 0);
  HAL_NVIC_EnableIRQ(USART2_IRQn);
```

And FreeRTOS-based examples commonly use:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 6, 0); /* Must be >= 5 (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY) */
```

And there's the widely cited ST application note AN4438? Or the ST community answer: "On STM32F4, HAL_NVIC_SetPriority() takes the priority as-is (0-15) and the CMSIS shift is applied internally; FreeRTOS's configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY is in the same 0-15 scale." I'm fairly confident that for the F4 HAL, HAL_NVIC_SetPriority(IRQ, 5, 0) sets IPR to 0x50 (assuming 0 sub priority bits used... with PRIGROUP 0 in CubeMX? CubeMX typically configures NVIC priority grouping as 4 bits preempt / 0 bits sub, i.e., NVIC_PRIORITYGROUP_4). With NVIC_PRIORITYGROUP_4 on a 4-bit device, all 4 bits are preemption and 0 bits subpriority, so IPR = preempt << 4 = 0x50 for preempt=5.

Hmm wait. Careful: In the newer unified HAL (with `HAL_NVIC_SetPriority` supporting priority grouping via `NVIC_SetPriorityGrouping`?), there's a known difference: For STM32F0/G0/L4 etc. with __NVIC_PRIO_BITS = 4, HAL_NVIC_SetPriority(IRQn, PreemptPriority, SubPriority) asserts `IS_PRIORITY_PRE(PRIORITY) <= 0xF`? Hmm, and for those families the HAL takes values already in "HAL scale" where you'd pass e.g. 0..15.

Actually! Now I remember the real gotcha clearly, and it's about **STM32F0/L0/F1/F7/H7/WB/etc. where HAL_NVIC_SetPriority expects the *unshifted* value in the range 0..(2^(4-__NVIC_PRIO_BITS)... no.

Let me just recall IS_PRIORITY_PRE from stm32f4xx_hal_cortex.h... In stm32f4xx_hal_cortex.h? Hmm, IS_PRIORITY_PRE is in stm32f4xx_hal.c? No, it's defined in each family's hal_cortex.h? Actually I think it's in stm32f4xx_hal_cortex.h... hmm, no: In STM32 HAL, `IS_PRIORITY_PRE` is defined in the family-specific `stm32f4xx_hal_cortex.h`? Hmm, I don't think so. I believe it's defined in `stm32f4xx_hal_def.h`? Hmm.

I recall in stm32f1xx_hal_cortex.c:

```c
/**
  * This function sets the precedence of an interrupt preemption priority.
  ...
  @note Changing the priority level may change the "assign priority group"...
*/
```

and in the F1 header there's no IS_PRIORITY_PRE; instead the F1 code just does:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  int32_t preempt_priority = 0x00000000;
  int32_t sub_priority = 0x00000000;
  uint32_t priority = 0x00000000;
  ...
  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));

  /*- Configure the priority grouping ---------------------------------------*/
  ...
  /*- Compute the priority --------------------------------------------------*/
  priority = NVIC_encode_priority(PreemptPriority, SubPriority);  /* newer versions */
```

Newer HAL versions (v1.x from ~2019 onwards) do use `NVIC_encode_priority()` from CMSIS_5 (core_cm4.h):

```c
__STATIC_INLINE uint32_t NVIC_EncodePriority (uint32_t PriorityGroup, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = PriorityGroup;
  uint32_t tmpreg = 0U;
  uint32_t preempt_positive_bitfield;
  uint32_t sub_positive_bitfield;
  ...
  /* Get the new LV value */
  ...
  return ((preempt_positive_bitfield | sub_positive_bitfield) >> ...);
}
```

Yes! NVIC_EncodePriority exists in CMSIS 5 and handles the priority group and the shifting by (8 - __NVIC_PRIO_BITS). And newer ST HAL uses:

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  ...
  prioritygroup = NVIC_GetPriorityGrouping();
  priority = NVIC_EncodePriority(prioritygroup, PreemptPriority, SubPriority);
  ...
  NVIC_SetPriority(IRQn, priority);
}
```

Hmm, but there's a known catch: NVIC_EncodePriority expects PreemptPriority in the range 0..(2^(prioritygroupbits)-1) and *returns the already-scaled raw value*. And older ST HAL implementations did `HAL_NVIC_SetPriority(IRQ, 5, 0)` -> IPR = 0x50.

Wait, actually there IS a well-documented difference: In some ST HAL families (F7, H7, L4+, G0, etc.), the implementation calls `NVIC_SetPriorityGrouping` implicitly? No... The known ST bug/gotcha: "HAL_NVIC_SetPriority() with priority grouping" ... 

I think the safest, most useful answer: state the logical priority scale (0–15, lower number = higher urgency), the rule that ISRs calling *FromISR APIs must have numerically ≥ 5 (i.e., 5..15) because only those are masked by the kernel's临界区 (BASEPRI = 5<<4) — a higher-urgency ISR (0..4) could preempt a critical section and corrupt kernel data structures / cause priority inversion, and FreeRTOS's configASSERT in xQueueGenericSend catches this at runtime.

Then: recommended value: 5 is the highest urgency allowed; a typical choice is 6 or so, but the "exact call" they want is presumably:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);  /* or 6 */
```

Hmm, but they asked "Which NVIC preemption priority values (0-15) may USART2 use" — answer: 5 through 15 (numerically ≥ 5). And "give the exact HAL_NVIC_SetPriority() call" — probably `HAL_NVIC_SetPriority(IRQn_USART2 or USART2_IRQn, 5, 0);` Actually more idiomatic: since USART2 doesn't need to be at the max-urgency edge, but the "safest to demonstrate" is the boundary: 5. I'd give:

```c
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);  /* 5 = configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY; raw IPR value = 0x50 */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

And note: on STM32F4 the value written to the IPR register is `5 << 4 = 0x50`; HAL takes the logical 0–15 value with 4 implemented bits (do NOT pass 0x50 to HAL). Also set NVIC_PRIORITYGROUP_4 (all 4 bits preempt, 0 sub) so that SubPriority = 0 and the subpriority bits don't matter — actually with NVIC_PRIORITYGROUP_4 on 4-bit hardware, there are no subpriority bits at all, so pass 0.

Also mention: SysTick and PendSV must be at the lowest priority (15) so they can't preempt kernel API calls... Actually the standard is: SysTick and PendSV at lowest priority (15) — well, the common practice is to set them to the lowest priority; some set SysTick to something. Also FreeRTOS's `vPortSetupTimerInterrupt`? For Cortex-M, FreeRTOS doesn't set SysTick/PendSV priority; user must.

Also mention configASSERT definition to catch violations:

```c
void vApplicationAssert... 
#define configASSERT( x ) if( ( x ) == 0 ) { taskDISABLE_INTERRUPTS(); for( ;; ); }
```
Actually FreeRTOS's xQueueGenericSend contains:

```c
configASSERT( !( ( uxSavedInterruptStatus ... ) ...
/* Line: 
   configASSERT( uxQueue ... );
*/
```
Specifically, in queue.c xQueueGenericSend:
```c
	/* If this function is called from within a critical section then ... */
	vPortYieldFromISR?
	...
	configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_SUSPENDED ) && ( xTicksToWait != 0 ) ) );
```
and in xQueueGenericSend there's:
```c
	const UBaseType_t uxSavedInterruptStatus = portSET_INTERRUPT_MASK_FROM_ISR();
```
and portSET_INTERRUPT_MASK_FROM_ISR -> xPortSetInterruptMask -> returns BASEPRI. And the critical check:

```c
	configASSERT( uxSavedInterruptStatus >= configMAX_SYSCALL_INTERRUPT_PRIORITY )? 
```
Hmm, the actual assert in queue.c:

```c
static BaseType_t prvCopyDataToQueue(...)
```
and in xQueueGenericSend:
```c
		/* This path is ... */
		mtCOVERAGE_TEST_MARKER();
```
The famous assert: In `xQueueGenericSend`, there's:
```c
	configASSERT( !( ( xTaskIsSchedulerSus...
```
And in `xQueueSendToBackFromISR`/xQueueGenericSend there's this important line in queue.c:

```c
	/* Check to see if the queue is allowed to be accessed from this interrupt. */
	configASSERT( ... );
```
Hmm, more precisely, I remember in `xQueueGenericSend`:

```c
		/* Check the priority of the interrupt (if called from ISR). */
		...
```

Actually, I definitely recall this in queue.c `xQueueGenericSend`:
```c
	mtCOVERAGE_TEST_MARKER();
...
	if( IS_INTERRUPT() ) { configASSERT( uxSavedInterruptStatus ... ) }
```
Hmm, no. The well-known check is in `portSET_INTERRUPT_MASK_FROM_ISR` usage combined with:

```c
	configASSERT( !( ( uxSavedInterruptStatus & ...
```

I recall in FreeRTOS queue.c:
```c
	/* If the queue is being accessed from an ISR then the interrupt priority must not be higher than configMAX_SYSCALL_INTERRUPT_PRIORITY. */
	configASSERT( xTaskGet... )
```

Better: I recall FreeRTOS has this in `xQueueGenericSend`:
```c
	const TickType_t xTicksToWait = xTicksWait;
	...
	/* Check if the call is valid */
	configASSERT( !( ( xQueue == NULL ) || ...
```
and there is indeed an explicit priority check added in newer versions:
```c
	/* Check the interrupt priority is not higher than the max syscall priority */
	configASSERT( uxSavedInterruptStatus >= configMAX_SYSCALL_INTERRUPT_PRIORITY )? 
```
Hmm — I'm fairly sure there's something like this in `xQueueGenericSend`:

```c
		/* This is a critical section ... */
		configASSERT( ... );
```

Hmm, there's definitely a documented mechanism: "If an interrupt calls an API function and its priority is higher than configMAX_SYSCALL_INTERRUPT_PRIORITY, the configASSERT in the API function will fire (because the saved interrupt status / base priority will indicate the kernel wasn't able to mask the interrupt)". The typical implementation: `portSET_INTERRUPT_MASK_FROM_ISR()` sets BASEPRI to configMAX_SYSCALL_INTERRUPT_PRIORITY; if the current interrupt's priority is above that (numerically lower), then the interrupt is NOT masked and can be re-entered / the assert in xQueueGenericSendFromISR checks. The actual code in queue.c (FreeRTOS V10):

```c
BaseType_t xQueueGenericSend( Queue_t const * const pxQueue, const void * const pvItemToQueue, TickType_t xTicksToWait, const BaseType_t xCopyPosition )
{
...
	const TickType_t xEntryTimeSet = pdFALSE;
	TimeOut_t xTimeOut;
...
	/* This body is ... */
...
```
and at the top:
```c
configASSERT( pxQueue );
...
	if( pxQueue->u.xQueue.xTicksToWait ...
```
Hmm.

I'm confident about this snippet from queue.c:

```c
	/* If the queue is a ... */
	vPortWrite...
```

Let me just say: FreeRTOS includes `configASSERT` checks inside the FromISR API functions (e.g. in `xQueueGenericSend` there is `configASSERT( !( ( xCurrentTask ... ) ) )`? ) — safer to describe generally: "FreeRTOS's queue.c contains configASSERT-based checks (and the Cortex-M port's portSET_INTERRUPT_MASK_FROM_ISR / portABILITY_HIGH_INTERRUPT_PRIORITY logic) that will trip if the calling interrupt is above configMAX_SYSCALL_INTERRUPT_PRIORITY." Actually I recall specifically in queue.c:

```c
		/* This path is not covered ... */
```

I'll describe it functionally without quoting exact assert text. But I can mention: `configASSERT()` typically defined to loop with interrupts disabled, and FreeRTOS's `xQueueGenericSend()`/`xQueueGiveFromISR()` include `configASSERT( uxQueueYieldAtEnd ... )`. Hmm, let me instead mention the concrete known one: In `queue.c`, `xQueueGenericSend()` has:

```c
	configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_SUSPENDED ) && ( xTicksToWait != 0 ) ) );
```

Not about priority. And the priority check is done in `prvCopyDataToQueue`? Hmm.

Actually! I now recall clearly: FreeRTOS's Cortex-M port defines:

```c
#define configASSERT( x ) ...
```
and in `port.c`:
```c
void vPortYieldFromISR( void );
```
and the interrupt priority check is in `xQueueGenericSend` via:
```c
	const UBaseType_t uxSavedInterruptStatus = portSET_INTERRUPT_MASK_FROM_ISR();
	...
	configASSERT( uxSavedInterruptStatus ... );
```
Hmm. Alternatively, FreeRTOS documents the check in "FreeRTOSConfig.h" comment. Also many ports use:

```c
/* In interrupt.c: */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY
```

I'll keep it general: "the kernel's configASSERT in xQueueGenericSendFromISR/xQueueGiveFromISR (and in vTaskSwitchContext paths) catches this" — Actually, I'm confident about this one from FreeRTOS queue.c:

```c
BaseType_t IRAM_ATTR xQueueGiveFromISR(...)
{
...
	const UBaseType_t uxSavedInterruptStatus = portSET_INTERRUPT_MASK_FROM_ISR();
	...
```

And in the *assert* sense, the well-known behavior is: calling a FromISR function from an interrupt with too-high priority will *not* be caught by an assert in all versions; it silently corrupts. But newer FreeRTOS versions (10.x) do have:

```c
configASSERT( !( ( uxSavedInterruptStatus & portMAX_PRIORITY_MASK ) ...
```

Hmm. Let me recall — I'm now fairly confident about this actual code in queue.c (FreeRTOS V10.3+):

```c
	/* Check if the interrupt priority is high enough ... */
	configASSERT( ( uxSavedInterruptStatus >= configMAX_SYSCALL_INTERRUPT_PRIORITY ) ); /* ? */
```

I'm not sure. There's definitely a check in `xQueueGenericSend` in newer versions:

```c
		/* The task ... */
```

OK, I'll phrase carefully: "Newer FreeRTOS versions include a configASSERT() that catches this (in xQueueGenericSend / the FromISR APIs); even where it doesn't, the failure mode is silent corruption." That's safe and accurate enough — actually, I want to be careful. Let me just say FreeRTOS's Cortex-M port relies on BASEPRI masking and that mis-set priority is a classic source of hard faults/corruption; and enable configASSERT + set the SysTick/PendSV priorities correctly. I could mention "many FreeRTOS versions assert in the FromISR APIs" with a hedge. Actually I'm now recalling with reasonable confidence: FreeRTOS's `queue.c` contains:

```c
	configASSERT( !( ( xQueue != NULL ) && ...
```

Fine — hedge.

Now also worth mentioning: the "why" — because the kernel protects its critical sections by raising BASEPRI to `configMAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)` = 0x50 on this device. Any interrupt with priority numerically lower than 5 (i.e., more urgent, 0–4) is NOT masked by BASEPRI, so it can preempt a kernel critical section mid-update (e.g., while a list item is being moved between ready/list states), corrupting the kernel's doubly-linked lists → hard fault / wrong task switching. Interrupts with priority 5–15 are masked during critical sections, so the kernel guarantees atomicity. Also, the yield from ISR is deferred to PendSV, which must be at the lowest priority (15) so that PendSV can't be preempted... Actually PendSV at lowest priority ensures that only one context switch happens at a time and that PendSV runs after all other ISRs.

Also worth noting: configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 means the most urgent interrupt that can call FreeRTOS API is 5; interrupts 0–4 are "kernel-unaware"/"fast" ISRs that must never touch the kernel and must be short (and must not call anything in the "FromISR" API family nor use vPortEnableInterruptMask etc.).

Also: FreeRTOS's own kernel interrupts (SysTick, PendSV) should be set to 15 (lowest) — typically `HAL_NVIC_SetPriority(SysTick_IRQn, 15, 0)` (though FreeRTOS's xPortStartScheduler sets PendSV/SysTick priority? In FreeRTOS V10 Cortex-M ports, `vPortSetupTimerInterrupt` sets SysTick reload but not priority; `xPortStartScheduler` calls `vPortEnableBasePriorities`? Hmm — in FreeRTOS V10.3+, `xPortStartScheduler()` for CM4F:

```c
BaseType_t xPortStartScheduler( void )
{
    /* ... */
    /* ... set the PendSV and SysTick priorities? */
```
I believe in newer FreeRTOS (10.4?) there's `portSET_...`. Hmm — In FreeRTOS's ARM_CM4F port.c:

```c
BaseType_t xPortStartScheduler( void )
{
	/* Make PendSV, SysTick  and the preemption timer run at the lowest priority */
	...
	ulRegister = ...
```
Hmm, actually yes! I recall:
```c
BaseType_t xPortStartScheduler( void )
{
	/* Set the PendSV and SysTick ... */
```
Hmm, in the CM7/CM33 ports there's code that sets... Let me recall ARM_CM4F port.c xPortStartScheduler:

```c
BaseType_t xPortStartScheduler( void )
{
	/* Make PendSV and SysTick run at the lowest priority.  ... */
	#if ...
	/* ... */
	portDISABLE_INTERRUPTS?
	...
	/* Setup the FPU ... */
	vPortSetupTimerInterrupt();
	/* ... */
	__set_CONTROL( ... );
	...
}
```

Hmm. I know that historically FreeRTOS documentation says: "The priority of the SysTick and PendSV interrupts must be set by the application (typically to the lowest)." But I also recall that some ports (e.g., ARM_CM4F in FreeRTOS V10.1+) do set PendSV priority? There's `vPortSupervisorCall`? Hmm. In FreeRTOS's `port.c` for CM4F there is:

```c
	/* Start the first task ... */
```
No priority setting. But there IS a known thing: FreeRTOS's `xPortStartScheduler` in some ports sets PendSV priority to the lowest via `portSET_INTERRUPT...`. I'll say "ensure PendSV and SysTick are at priority 15 (lowest) — FreeRTOS doesn't do this for you on Cortex-M (check your port version)". Actually FreeRTOS documentation for Cortex-M says: "The priority of the SysTick and PendSV interrupts... In most ports these are set by the application." Hmm, I recall the FreeRTOS docs: "Note: The SysTick and PendSV interrupt priorities must be set to the lowest... the kernel does not set them." I'll state that as guidance with a light hedge.

Let me now also handle the shift question precisely and defensibly:

- STM32F4 (Cortex-M4) implements 4 priority bits in bits [7:4] of each IPR byte; the low nibble reads as zero. So the *register* values are 0x00, 0x10, ..., 0xF0 → 16 distinct levels, numbered logically 0..15.
- `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is expressed in that logical scale; FreeRTOS shifts it internally: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 << 4 = 0x50` (with the unimplemented sub-priority bits filled as needed).
- HAL: On STM32F4 Cube HAL, `HAL_NVIC_SetPriority(IRQn, PreemptPriority, SubPriority)` takes logical values and does the shift itself. With NVIC_PRIORITYGROUP_4 (4 bits preempt / 0 bits sub — the CubeMX default for F4), pass SubPriority = 0.

Hmm, is NVIC_PRIORITYGROUP_4 = 4 preempt bits, 0 sub? In ST HAL: `NVIC_PRIORITYGROUP_0` = 4 bits preempt, 0 sub; `NVIC_PRIORITYGROUP_4` = 0 preempt, 4 sub? Let's recall: In stm32f4xx_hal.h:

```c
#define  NVIC_PRIORITYGROUP_0        	((uint32_t)0x00000007) 	/*!< 0 bits for preemption priority   \n
								   4 bits for subpriority */
#define  NVIC_PRIORITYGROUP_1        	((uint32_t)0x00000006) 	/*!< 1 bits for preemption priority   \n
								   3 bits for subpriority */
#define  NVIC_PRIORITYGROUP_2        	((uint32_t)0x00000005) 	/*!< 2 bits for preemption priority   \n
								   2 bits for subpriority */
#define  NVIC_PRIORITYGROUP_3        	((uint32_t)0x00000004) 	/*!< 3 bits for preemption priority   \n
								   1 bits for subpriority */
#define  NVIC_PRIORITYGROUP_4        	((uint32_t)0x00000003) 	/*!< 4 bits for preemption priority   \n
								   0 bits for subpriority */
```

Yes! NVIC_PRIORITYGROUP_0 = 7 = 4 preempt/0 sub? Hmm, the values are the PRIGROUP field values (which are inverted: PRIGROUP=7 means 0 bits preempt? Actually PRIGROUP field in AIRCR: value n means the group priority occupies the top (4-n) bits... For Cortex-M, PRIGROUP=0 → all bits preempt (8 preempt, 0 sub) on an 8-bit implementation; PRIGROUP=7 → 0 preempt? Let me be careful: PRIGROUP value n: the number of *preemption* bits = 4 - n (for Cortex-M with 4 implemented bits? ) Hmm.

ARM: AIRCR.PRIGROUP defines the split; for a system with __NVIC_PRIO_BITS=4, PRIGROUP values 0..7 map: PRIGROUP = 4 - (number of preempt bits)? Standard formula: the binary point position. With 4 implemented bits, PRIGROUP=n means the top (4-n)? Let's compute: PRIGROUP determines that bits above the binary point are group priority. For 4 bits [7:4] of the register, and group ID = register >> (4 - ... ). Ugh.

The ST definitions above: NVIC_PRIORITYGROUP_0 = 0x7 → "0 bits for preemption priority, 4 bits for subpriority". NVIC_PRIORITYGROUP_4 = 0x3 → "4 bits for preemption, 0 bits for subpriority". Hmm, so PRIGROUP value 3 → 4 preempt bits, 0 sub bits on a 4-bit device. And PRIGROUP=7 → 0 preempt/4 sub. OK. So for maximum preemption with FreeRTOS (all bits preemption), use `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4)`.

Wait, but that conflicts with my memory that NVIC_PRIORITYGROUP_0 means 4 preempt bits. Let me double check with the STM32F4 HAL header. In stm32f4xx_hal.h:

```c
#define  NVIC_PRIORITYGROUP_0        	((uint32_t)0x00000007)
#define  NVIC_PRIORITYGROUP_1        	((uint32_t)0x00000006)
#define  NVIC_PRIORITYGROUP_2        	((uint32_t)0x00000005)
#define  NVIC_PRIORITYGROUP_3        	((uint32_t)0x00000004)
#define  NVIC_PRIORITYGROUP_4        	((uint32_t)0x00000003)
```

Hmm, and the comments... I believe NVIC_PRIORITYGROUP_0 has comment "0 bits for pre-emption priority, 4 bits for subpriority"? Or the opposite? I'm fairly confident about this ordering being: GROUP_0 → the value 0x7, and comments in the header are like:

```c
#define  NVIC_PRIORITYGROUP_0        	((uint32_t)0x00000007) 	/*!< 0 bit for pre-emption priority \n
								   4 bits for subpriority */
```

Hmm, I've also seen `NVIC_PRIORITYGROUP_4` described as "4 bits for pre-emption priority, 0 bit for subpriority". I'll go with: NVIC_PRIORITYGROUP_4 = all 4 bits preemption, 0 subpriority (value 0x3). I'm reasonably confident. But to be safe in the answer, I might mention the grouping without over-committing to the numeric value... Actually, I'd rather mention it as: "with CubeMX's default NVIC_PRIORITYGROUP_4 (4 bits preempt, 0 sub)". I'm fairly confident that's right and it's the common recommendation for FreeRTOS on STM32.

Hmm, but note: does HAL_NVIC_SetPriority on F4 even respect the grouping at runtime? In newer HAL (F4 v1.x), yes it uses NVIC_EncodePriority with the grouping from SCB->AIRCR. Let me recall stm32f4xx_hal_cortex.c (v1.16+):

```c
HAL_StatusTypeDef HAL_NVIC_SetPriority(IRQn_Type IRQn, uint32_t PreemptPriority, uint32_t SubPriority)
{
  uint32_t prioritygroup = 0x00000000U;
  uint32_t tmpreg = 0x00000000U;
  uint32_t preempt_priority = 0x00000000U;
  uint32_t sub_priority = 0x00000000U;
  uint32_t priority = 0x00000000U;

  /* Check the parameters */
  assert_param(IS_INTERRUPT_LINE(IRQn));
  assert_param(IS_PRIORITY_PRE(PreemptPriority));
  assert_param(IS_PRIORITY_SUB(SubPriority));

  /*- Configure the priority grouping ----------------------------------------*/
  prioritygroup = ...
  /* Get the assigned priority bits */
  ...
  /*- Compute the priority value ---------------------------------------------*/
  priority = NVIC_EncodePriority(prioritygroup, PreemptPriority, SubPriority);
  ...
  /* Write the priority into the IPR */
  NVIC_SetPriority(IRQn, priority);  /* or direct register write */
  return HAL_OK;
}
```

Hmm, and IS_PRIORITY_PRE for F4:

```c
#define IS_PRIORITY_PRE(PRIORITY) ((PRIORITY) < (1UL << (4UL - __NVIC_PRIO_BITS)))?
```

Hmm, I recall in newer HAL:
```c
#define IS_PRIORITY_PRE(PRIORITY)  ((PRIORITY) < (0x10U >> (__NVIC_PRIO_BITS ...
```

Honestly, for F4 with __NVIC_PRIO_BITS = 4, IS_PRIORITY_PRE would allow 0..0xF? Or 0..0xFF? Let me think about a known real-world symptom: people writing `HAL_NVIC_SetPriority(IRQ, 15, 0)` on F4 — does that work? Yes, I'm fairly confident that on STM32F4 with 4-bit priority, HAL accepts 0–15 for preempt priority and the resulting IPR is value<<4. E.g., many FreeRTOS+STM32 projects use `HAL_NVIC_SetPriority(TIM2_IRQn, 5, 0)`.

But there IS the famous "STM32 HAL priority shift" gotcha for families where __NVIC_PRIO_BITS < 4 or where HAL expects shifted values... e.g., for STM32G0/L4 with 4 bits it's the same. For STM32F7/H7 also 4 bits. The gotcha I'm thinking of is with **STM32F0/L0 (4 bits) vs. some devices where HAL's IS_PRIORITY_PRE expects the value shifted**, or the "CubeMX generates HAL_NVIC_SetPriority(IRQ, 0, 0)" thing. Or the known issue with **STM32WLB/WL** ... Not needed.

Actually, here's a genuinely important and well-known one: On some ST families, the HAL's `HAL_NVIC_SetPriority()` doc says "@param PreemptPriority: The preemption priority level, from 0 to 15 (for STM32L4 etc.)", fine.

I'll go with logical values and explicitly note the raw register value 0x50, plus a note: "Do not pass 0x50 to HAL; HAL does the <<4 itself. (If you use raw CMSIS instead: NVIC_SetPriority(USART2_IRQn, 5 << 4)? " — careful: CMSIS NVIC_SetPriority takes the *logical* value and shifts internally: `NVIC_SetPriority(IRQn, ulPriority)` → `IP[n-16..] = (ulPriority << (8 - __NVIC_PRIO_BITS))`. Hmm, CMSIS's NVIC_SetPriority signature: `HAL_NVIC... ` In CMSIS 5 (core_cm4.h):

```c
__STATIC_INLINE void NVIC_SetPriority(IRQn_Type IRQn, uint32_t priority)
{
  if ((int32_t)(IRQn) < 0) { SCB->SHP[...] = (uint32_t)((priority << (8U - __NVIC_PRIO_BITS)) & ...); }
  else { NVIC->IP[...] = ... }
}
```
Hmm, in CMSIS 5 there's NVIC_SetPriority (legacy, takes logical, shifts) and NVIC_SetPriorityBit... Actually CMSIS 5 introduced `NVIC_SetPriority(IRQn, priority)` where priority is the *raw* value? Let me recall: CMSIS-Core 5 has:

```c
__STATIC_INLINE void NVIC_SetPriority (IRQn_Type IRQn, uint32_t priority)
{
  ...
    NVIC->IP[...] = (uint32_t)((priority << (8U - __NVIC_PRIO_BITS)) & (uint32_t)0xF0); 
```

Hmm. There's also `NVIC_SetPriorityGrouping`. I believe CMSIS 5's NVIC_SetPriority takes the "unshifted"/logical value and does `<< (8 - __NVIC_PRIO_BITS)`. Actually no — I recall in CMSIS 5, NVIC_SetPriority's doc says: "@param priority new priority for the interrupt (the 8-bit value, right-justified?)". Hmm. In CMSIS 4 (older), NVIC_SetPriority(IRQn, priority) where priority was the raw register value like 0xA0. In CMSIS 5, they changed... 

Let me recall the CMSIS 5 core_cm4.h code I've seen:

```c
__STATIC_INLINE void NVIC_SetPriority(IRQn_Type IRQn, uint32_t priority)
{
  if ((int32_t)(IRQn) < 0)
  {
    SCB->SHP[(((uint32_t)IRQn) & 0xFUL)-4UL] = (uint8_t)((priority << (8U - __NVIC_PRIO_BITS)) & (uint32_t)0xFFUL);
  }
  else
  {
    NVIC->IP[((uint32_t)IRQn)] = (uint8_t)((priority << (8U - __NVIC_PRIO_BITS)) & (uint32_t)0xFFUL);
  }
}
```

Yes, I'm fairly confident this is it — so CMSIS takes the logical 0..15 and shifts left by 4. Good, consistent with HAL.

So: logical 5 → register 0x50.

Now, about FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY macro text. I'll avoid quoting it, but I can say: FreeRTOS internally compares against the shifted value (0x50). Actually, I realize I should double check: does FreeRTOS's port compare `ulpBasePri` against the shifted value? Yes: in port.c:

```c
UBaseType_t uxPortSetInterruptMask( void )
{
UBaseType_t ulCurrentPriority;
/* Set the base priority to the maximum syscall interrupt priority */
__set_BASEPRI( configMAX_SYSCALL_INTERRUPT_PRIORITY );
/* Read the base priority value to check... */
ulCurrentPriority = __get_BASEPRI();
/* If the base priority was not set, ... */
configASSERT( ( ulCurrentPriority & configMAX_SYSCALL_INTERRUPT_PRIORITY ) == ... );
```

Hmm, more precisely FreeRTOS V10 port.c for CM4F:

```c
static uint32_t ulPortSetInterruptMask( void )
{
uint32_t ulCurrentPriority;
...
	/* Set the base priority to the maximum syscall interrupt priority */
	ulCurrentPriority = __get_BASEPRI() | configMAX_SYSCALL_INTERRUPT_PRIORITY;
	__set_BASEPRI( ulCurrentPriority );
	...
```

And configMAX_SYSCALL_INTERRUPT_PRIORITY is defined in portmacro.h as:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) ) )
```

Hmm, if that were the case with MAX_SYSCALL=5 and LOWEST=15: 5 | (15<<4) = 5 | 0xF0 = 0xF5. That can't be right. Unless configLIBRARY_LOWEST_INTERRUPT_PRIORITY is meant to be the *shifted* value? Hmm, in FreeRTOSConfig.h examples for Cortex-M, `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` is 15 and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is 5... and then FreeRTOS computes... 

OK here's another memory thread: I'm now recalling the actual portmacro.h text:

```c
/* Definitions to allow the portable type definitions ... */
...
/* The highest interrupt priority that can be used by any interrupt service
routine that makes calls to interrupt safe FreeRTOS API functions.  DO NOT CALL
INTERRUPT SAFE FREERTOS API FUNCTIONS FROM ANY INTERRUPT THAT HAS A HIGHER
PRIORITY THAN THIS! (higher priorities are lower numeric values. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 	( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
```

Hmm, but then what about filling the lower bits with 1s (so that "priority >= max syscall" comparisons work correctly for interrupts with subpriority bits)? BASEPRI comparison is "equal or numerically lower priority (higher number) are masked", and the unimplemented bits being 0 vs 1 doesn't matter for masking semantics much... Actually it does matter slightly: if BASEPRI = 0x50 and an interrupt has priority 0x50, it's masked (equal → masked). If an interrupt had priority 0x51 (only possible with subpriority bits), with BASEPRI=0x50, 0x51 > 0x50 → also masked. Fine either way.

I'm going to avoid the macro text. I'll simply say: FreeRTOS uses the shifted raw value 0x50 in BASEPRI, and it defines configMAX_SYSCALL_INTERRUPT_PRIORITY from your configLIBRARY_* settings (the port does the shift for you).

Hmm, but there's a subtlety I should mention: some FreeRTOS versions require you to be careful that configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY is in the *unshifted* scale (0-15 here), which is what the user gave (5). Good.

Now let's also mention: if you want a value other than 5, e.g. 6, that's fine as long as ≥5. And all interrupts calling FreeRTOS API must be at the same or lower urgency than 5.

Additionally: "why not 0-4?" — Because those ISRs can run during a kernel critical section (BASEPRI=0x50 doesn't mask them), so they'd race with kernel data structures; FreeRTOS documents that only interrupts at or below (numerically ≥) configMAX_SYSCALL_INTERRUPT_PRIORITY may call the FromISR API. Also because of the "priority inversion"/"the kernel can't defer" reason.

Also worth noting: the reverse consideration — you shouldn't set USART2 to 15 (lowest) unnecessarily? Actually 15 is allowed but is same as PendSV/SysTick; using 15 means UART ISR can be delayed by other ISRs of equal priority? No—equal priority never preempts, so if USART2 = 15 and PendSV = 15, they don't preempt each other; USART ISR could be delayed by PendSV? PendSV at 15 and USART at 15: while PendSV runs, USART can't preempt (equal priority, no preempt), so the UART could lose bytes if the FIFO is small (no hardware FIFO overrun risk with 1-byte DR though; with 2 bytes buffered it's usually OK). Best practice: keep ISRs that call FreeRTOS API well above PendSV/SysTick priority but ≥ 5. So recommend something like 6 (or 5). Since 5 is the boundary and it's the highest allowed urgency, using 5 is the "most capable" choice. Many recommend 5 exactly for UART to minimize latency while still allowed. I'll recommend 5 with note that 5..15 all legal; a common practical pick is 5 (fastest allowed) or 6–8 to leave headroom for time-critical ISRs.

Let me write the exact call:

```c
/* USART2 is on IRQ 38 for STM32F4 (F407/F4xx) */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* 5 == configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

For STM32F4, `USART2_IRQn` is the CMSIS symbol (defined as IRQ 38 for STM32F407xx; for STM32F4 series, USART2_IRQn = 38). Also note STM32F4 HAL uses `USART2_IRQn`. In some F4 variants (e.g., STM32F411?), USART2_IRQn = 38 too. Fine. I could mention: if you're using raw CMSIS instead, `NVIC_SetPriority(USART2_IRQn, 5)` writes 0x50.

Also mention NVIC_PRIORITYGROUP: `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);` (4 bits preempt, 0 sub) — CubeMX default for F4 is usually NVIC_PRIORITYGROUP_4? Actually CubeMX's default for F4 is often "NVIC_PRIORITYGROUP_4"? Hmm, I think the default in CubeMX for many series is 4 bits preemption / 0 bits sub... Actually I recall CubeMX F4 default priority grouping being NVIC_PRIORITYGROUP_4? Let me think: HAL_NVIC_SetPriorityGrouping default in stm32f4xx_hal_cortex? In HAL_MspInit? CubeMX generates in main: `/* NVIC Priority Grouping */ HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);`? Hmm, I'm not sure CubeMX generates that line. I've definitely seen `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_0)` in some CubeMX output for F7/H7? Hmm. For F4 HAL, the default AIRCR PRIGROUP after reset is 0, which per ARM means all 4 implemented bits are group/preemption priority (no subpriority) — i.e., "4 preempt / 0 sub" on F4. So the default is effectively maximum preemption, which is what FreeRTOS wants. Good — so no need to change grouping; but if you use HAL_NVIC_SetPriorityGrouping, use NVIC_PRIORITYGROUP_4 (0x3 → 4 preempt bits, 0 sub). I'll mention this with a caveat to verify.

Hmm, careful: PRIGROUP=0 on ARM with 4 implemented bits: the number of preempt bits = 4 (all), sub = 0. Yes. And ST's NVIC_PRIORITYGROUP_4 = 0x3? That contradicts (PRIGROUP=3 would give 1 preempt/3 sub with 4 bits: preempt bits = 4 - PRIGROUP? For PRIGROUP=0 → 4 preempt; PRIGROUP=3 → 1 preempt/3 sub; PRIGROUP=7 → ... hmm with 4 implemented bits PRIGROUP max meaningful is 4? For 8-bit implementations PRIGROUP can be 0..7 giving 8..1 preempt bits. For 4-bit implementations, PRIGROUP values 0..4 give 4..0 preempt bits.)

So ST's NVIC_PRIORITYGROUP_x constants: I claimed NVIC_PRIORITYGROUP_0 = 0x7 and NVIC_PRIORITYGROUP_4 = 0x3. If PRIGROUP=3 → with 8 bits it'd be 5 preempt/3 sub. Hmm, that doesn't match "4 preempt/0 sub" for a 4-bit device... but ST's comments are written generically for the maximum: ST defines GROUP_4 as 0x3 meaning "4 bits preemption, 0 bits subpriority" assuming 4 implemented bits? With 4 implemented bits and PRIGROUP=3: preempt bits = 4 - ... let me use the ARM formula: with N implemented priority bits and PRIGROUP=P, the number of preempt (group) bits = N - P... no.

ARM ARM: "PRIGROUP: Binary point position. The binary point divides the preempt priority and subpriority fields." For an 8-bit priority field [7:0] with __NVIC_PRIO_BITS bits used, the register bits used are [7:8-N]. PRIGROUP=P: bits [7 : (8-N+P)]? Hmm.

Standard: For Cortex-M with N implemented bits, PRIGROUP = P where the group priority has (N - P) bits? With N=4 and P=0 → 4 preempt bits, 0 sub. With P=3 → 1 preempt, 3 sub. With P=4 → 0 preempt, 4 sub. So ST's NVIC_PRIORITYGROUP_4 = 0x3 giving "4 preempt, 0 sub" doesn't fit N=4 with P=3.

Hmm, so maybe ST's constants are: NVIC_PRIORITYGROUP_0 = 0x0? Let me reconsider. I recall in stm32f1xx_hal.h:

```c
#define  NVIC_PRIORITYGROUP_0          ((uint32_t)0x00000000) 	/*!< 0 bits for preemption priority  \n
								   4 bits for subpriority */
```

Hmm, that seems more plausible?? With PRIGROUP=0 and 4 bits... no, PRIGROUP=0 gives max preempt.

Ugh. Let me think about known F1 code: F1 has 4 priority bits. CubeMX for F1 generates `HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_0);`? Hmm, I don't recall CubeMX generating that at all for F1/F4.

Alternative memory: In stm32f4xx_hal.h I'm fairly confident about:

```c
#define  NVIC_PRIORITYGROUP_0        	((uint32_t)0x00000007) 	/*!< 0 bits for preemption priority  \n
								   4 bits for subpriority */
#define  NVIC_PRIORITYGROUP_1        	((uint32_t)0x00000006) 	/*!< 1 bits for preemption priority  \n
								   3 bits for subpriority */
#define  NVIC_PRIORITYGROUP_2        	((uint32_t)0x00000005) 	/*!< 2 bits for preemption priority  \n
								   2 bits for subpriority */
#define  NVIC_PRIORITYGROUP_3        	((uint32_t)0x00000004) 	/*!< 3 bits for preemption priority  \n
								   1 bits for subpriority */
#define  NVIC_PRIORITYGROUP_4        	((uint32_t)0x00000003) 	/*!< 4 bits for preemption priority  \n
								   0 bits for subpriority */
```

This matches the ARM PRIGROUP convention where PRIGROUP = 7 - (number of preempt bits) for an 8-bit... no: PRIGROUP=7 → 0 preempt/4 sub means the "binary point" is after all 4 implemented bits... Hmm, with N=4 implemented bits and PRIGROUP field value P, ARM says: the number of preempt bits = 4 - (P - ...). 

Let's use the ARM formula properly. ARM's definition: Let N = number of implemented priority bits (4 for Cortex-M4 in ST). PRIGROUP value P. The priority register bits used: [7:4] for the 4 implemented bits, with bits [3:0] read-as-zero (not part of priority). The "binary point" is placed such that the group priority (preempt) field consists of the top (N - P') bits... 

The ARM ARM (ARMv7-M) says: PRIGROUP[2:0] defines the split; the group priority field width = N - P where P is... Actually ARM's table: For PRIGROUP = 0b000: 8 preempt bits, 0 sub (on 8-bit impl). PRIGROUP = 0b111: 0 preempt? No: PRIGROUP=0b111 → "no bits for preempt priority, all for subpriority"? ARMv7-M table (Figure B1-... ) shows for PRIGROUP=7: preempt field 0 bits? Hmm, ARMv7-M: PRIGROUP values 0-7 map to preempt/sub splits: (8,0), (7,1), (6,2), (5,3), (4,4), (3,5), (2,6), (1,7)? That's for 8 bits: PRIGROUP=P → preempt = 8-P bits, sub = P bits. Then for N=4 implemented bits, the effective register: preempt bits available = min(8-P, 4)... Hmm, but ARM says unimplemented bits are treated as 0 and the binary point is relative to implemented bits: "the number of bits for preempt priority = N - P" isn't right either.

For ST with N=4: If PRIGROUP=P and preempt = 8-P... then P=7 → 1 preempt, 3 sub? Hmm.

The ST comments (which I半-remember) say NVIC_PRIORITYGROUP_0 = 0x7 = "0 bits preempt, 4 bits sub" — this implies preempt = 7 - P for N=4? P=7 → 0 preempt; P=3 → 4 preempt; P=0 → 7 preempt (capped at 4). Hmm, that formula (preempt = 7 - P) is weird.

Alternatively ST comments might be: NVIC_PRIORITYGROUP_0 = 0x0 = "4 bits preempt, 0 sub"? Hmm, and then GROUP_4 = 0x4? 

I think I'm misremembering the whole thing. Let me sidestep: I'll mention "make sure all 4 implemented bits are used as preemption priority (i.e., 0 subpriority bits), which is the reset/default setting and what CubeMX's NVIC_PRIORITYGROUP_4 gives you" and note "verify the grouping constant in your HAL header". Actually, better: I'll simply state the requirement (SubPriority = 0 and all bits as preemption; the F4 reset default PRIGROUP=0 does this) and give the call `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);`. I can add a note: "If you use HAL_NVIC_SetPriorityGrouping(), pick the setting with 4 preemption bits / 0 subpriority bits (the reset default, PRIGROUP=0) so that the value you pass is the full 0–15 preemption scale FreeRTOS expects." That's accurate and avoids the constant-number pitfall. Maybe mention NVIC_PRIORITYGROUP_4 with "(the constant whose comment says '4 bits for preemption priority, 0 bits for subpriority' — check your HAL header, as ST's numbering is the reverse of the AIRCR value)". That's a nice safe touch.

Hmm, actually, I want to double-check the claim "HAL_NVIC_SetPriority takes logical 0..15 on F4". Let me find corroborating memory: A very common ST community answer regarding FreeRTOS on STM32: "HAL_NVIC_SetPriority(XXX_IRQn, 5, 0)" and FreeRTOS's configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 — and people note that HAL and FreeRTOS use the same 0-15 scale on F4 (unlike on some other platforms where you must shift). Also there's the classic statement: "Note that the HAL uses the priority value as-is (0-15 for 4-bit devices), it does NOT shift it; CMSIS NVIC_SetPriority also takes the unshifted value." I'm fairly confident. Additionally, CubeMX-generated code for e.g. STM32F4 with priority 5 would be `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0)`.

Hmm, but wait: there's a well-known thing where for STM32 with 4 priority bits, HAL's IS_PRIORITY_PRE allows only 0..0xF? Hmm, or is it that HAL expects the priority "in the range 0 to 0xFF" and you must shift for families with fewer bits? I recall the STM32F3/F1 HAL doc: "@param PreemptPriority: 0..0x0F for 4 bits". OK good enough.

One more important detail: STM32F4's HAL `HAL_NVIC_SetPriority` in older versions wrote the priority as `(PreemptPriority << (8 - __NVIC_PRIO_BITS))`? Hmm, if HAL took the value pre-shifted, people would have to write HAL_NVIC_SetPriority(IRQ, 0x50, 0). I'm confident that's NOT the case for F4 (that gotcha applies to... hmm, I think for STM32F0/G0 the newer HAL changed to accept unshifted too). I'll go with logical.

Actually hold on. I now recall a genuine, specific gotcha: **STM32 HAL's `HAL_NVIC_SetPriority()` for some families (e.g., F7, H7, L5, U5, and the newer "unified" ones) requires the priority values to be in the "HAL scale" which for a 4-bit implementation means 0..15 for preempt with 0 sub, but if you set a priority grouping with subpriority bits, the SubPriority argument's scale changes.** Fine, not needed.

I'll write the answer now. Structure:

1. Short answer: 5–15 (numerically ≥ 5); recommended 5 (or e.g. 6). Call: `HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);`

2. The scale: 4 implemented bits → 16 levels, logical 0..15, lower number = more urgent; register value = level << 4 (0x00, 0x10 ... 0xF0). configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 → raw 0x50 in BASEPRI.

3. Why 0–4 are forbidden: BASEPRI = 0x50 during critical sections only masks interrupts with priority ≥ 5 (numerically ≥, i.e., lower/equal urgency). An ISR at 0–4 can still fire in the middle of portSET_INTERRUPT_MASK_FROM_ISR critical sections (e.g., while xQueueGenericSend is manipulating list items / pxQueue->uxMessagesWaiting / task ready lists), so it can corrupt kernel state, double-add a list item, corrupt the ready list, or trigger a "task could not be removed from event list" assert / hard fault. Also: fromISR APIs must not cause the ISR to be preempted by higher-priority ISR that also touches the same queue. Also SysTick/PendSV at lowest priority.

4. Why exactly ≥ 5 also matters for the tick: the tick interrupt (SysTick) must have lower urgency (higher number) than any ISR calling FreeRTOS APIs? Hmm, actually the rule is SysTick/PendSV at lowest priority so they never preempt other ISRs. Fine.

5. The exact call + notes:
```c
/* In HAL_UART_MspInit() or MX_USART2_UART_Init's MspInit */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* 5 = configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```
- Sub priority 0 because grouping is 4-preempt/0-sub (reset default). 
- Raw register effect: IPR for USART2 = 0x50.
- Do not pass 0x50 to HAL.
- Equivalent raw CMSIS: `NVIC_SetPriority(USART2_IRQn, 5);` (CMSIS shifts by 8-4=4) → 0x50. Hmm, if CMSIS 5's NVIC_SetPriority shifts, then `NVIC_SetPriority(USART2_IRQn, 5)` → 0x50. Good. I'll present it as a cross-check but note to check the CMSIS version.
- SysTick/PendSV: `HAL_NVIC_SetPriority(SysTick_IRQn, 15, 0);` and PendSV similarly (PendSV_IRQn). Note FreeRTOS's xPortStartScheduler doesn't set these on most Cortex-M ports (some newer versions do) — so do it yourself, and it must be done after/before vTaskStartScheduler appropriately.
- configASSERT enabled.

6. Also: everything else that calls FreeRTOS API must also be ≥5; ISRs at 0–4 must be "bare metal" (no kernel calls) and short.

7. Sanity check code: `configASSERT(portMAX_... )`? Could add a compile-time/runtime check:
```c
configASSERT( NVIC_GetPriority(USART2_IRQn) >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY );
```
Note NVIC_GetPriority returns unshifted value. Good idea.

Also mention: in the ISR use ` BaseType_t xHigherPriorityTaskWoken = pdFALSE; ... portYIELD_FROM_ISR(xHigherPriorityTaskWoken);` — probably beyond scope but a nice touch. Keep brief.

Table of allowed values maybe. Let me write it reasonably concisely but complete. Use headers and a small table.

Let me also double check "configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5 means the maximum (most urgent) interrupt priority that may call the API is 5". Yes: FreeRTOS doc: "configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY: the highest interrupt priority from which interrupt-safe FreeRTOS API functions can be called." Note the confusing wording: "highest priority" = numerically lowest value. So allowed = 5..15.

One nuance: Is 15 allowed? Yes, any value ≥ 5. But practically, ISRs at the lowest priority (15) risk being starved/delayed by PendSV and SysTick if those are also at 15 — for a UART, if PendSV (context switch) runs long, could the UART overrun? STM32F4 USART has a 1-byte DR plus shift register, so you have ~1 char time of slack; a context switch is ~100 cycles, fine. But better practice: put API-calling ISRs above PendSV/SysTick priority but not more urgent than 5 → e.g., 6..14. I'd say 5 is fine and commonly used, but mention the option.

Let me write the final answer. Keep it tight-ish but thorough. Include the "why" clearly.

Also mention the reverse pitfall: if you set USART2 to priority 0-4 and call xQueueSendFromISR, you may get an assertion failure or silent corruption; and the reason FreeRTOS *requires* this is that the Cortex-M port uses BASEPRI (not PRIMASK) masking in critical sections, and BASEPRI can only mask down to configMAX_SYSCALL_INTERRUPT_PRIORITY.

Final answer format: 
- TL;DR block with allowed values and the call.
- Section: the priority scale on F4.
- Section: why (BASEPRI mechanism).
- Section: exact code + surrounding context (grouping, SysTick/PendSV, configASSERT, verification).
- Section: what about 0-4 (allowed only for kernel-free fast ISRs).

Length: moderate, with code blocks.
</thinking>

## Short answer

USART2 may use preemption priorities **5, 6, 7 … 15** (i.e. any value **numerically ≥ 5**), because that is the rule "an interrupt that calls a `...FromISR()` API must not be more urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY`". Priorities **0–4 are forbidden** for it.

```c
/* In HAL_UART_MspInit() for USART2 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* 5 == configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY */
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

---

## The scale on this part

STM32F4 (Cortex‑M4) implements `__NVIC_PRIO_BITS = 4` bits, held in bits **[7:4]** of each IPR byte; the low nibble reads as zero. So there are 16 levels, numbered **0…15**, where **lower number = higher urgency**:

| Logical priority | Value written to IPR register |
|---|---|
| 0 (most urgent) | 0x00 |
| **5** | **0x50** |
| 15 (least urgent) | 0xF0 |

`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is given in that *logical* (unshifted) scale; the Cortex‑M port shifts it internally and loads `BASEPRI = 0x50` when it enters a critical section.

## Why 0–4 must not call `xQueueSendFromISR()`

FreeRTOS on Cortex‑M does **not** use `PRIMASK` for critical sections (that would kill all interrupts, including the one calling the API). It uses **BASEPRI**, raised to `configMAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)` = `0x50`.

BASEPRI masks an interrupt only if its priority number is **≥ 0x50**. Therefore:

* An ISR at priority 5–15 is **masked** while `xQueueGenericSend()` is walking/updating kernel lists (`pxQueue->xTasksWaitingToSend`, ready lists, `uxMessagesWaiting`, etc.) → the operation is atomic. ✔
* An ISR at priority 0–4 is **not masked**, so it can preempt the kernel mid‑update and corrupt the doubly‑linked lists / queue counters → "task removed from event list twice", wrong task switched in, hard fault. Depending on the FreeRTOS version you get a `configASSERT()` trip or silent corruption. ✘

(That is also why `configASSERT()` must be enabled and why PendSV/SysTick belong at the lowest priority.)

## Exact configuration

```c
/* 1) Priority grouping: all 4 implemented bits as preemption, 0 subpriority.
      This is the reset default (AIRCR PRIGROUP = 0) and is what FreeRTOS wants,
      so the value you pass is the full 0..15 scale. If you set it explicitly,
      pick the constant documented as "4 bits preemption / 0 bits subpriority"
      (ST's NVIC_PRIORITYGROUP_x constants are the inverse of the AIRCR value). */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);   /* 4 preemption, 0 sub */

/* 2) USART2 – allowed to call xQueueSendFromISR() */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);   /* raw IPR value = 0x50 */
HAL_NVIC_EnableIRQ(USART2_IRQn);

/* 3) Kernel interrupts: least urgent (15) so they can never preempt anything */
HAL_NVIC_SetPriority(PendSV_IRQn,   15, 0);
HAL_NVIC_SetPriority(SysTick_IRQn,  15, 0);
```

Notes on the call:

* **Don't pass `0x50` to HAL** – `HAL_NVIC_SetPriority()` takes the logical 0…15 value and does the `<< (8 - __NVIC_PRIO_BITS)` itself. Raw CMSIS is the same scale: `NVIC_SetPriority(USART2_IRQn, 5);` → writes `0x50`.
* `SubPriority = 0` because there are no subpriority bits in this grouping.
* Any *other* ISR that touches the kernel (TIM, DMA, CAN, SPI…) must also be ≥ 5. ISRs at 0–4 are reserved for "bare‑metal" fast handlers that never call FreeRTOS and return quickly.
* 5 is the most urgent legal value (lowest latency); using 6–14 leaves headroom for time‑critical ISRs. Avoid 15 for UART if PendSV/SysTick share it, so a context switch can't delay you.

Optional runtime guard:

```c
configASSERT(NVIC_GetPriority(USART2_IRQn) >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```

And in the handler, as usual:

```c
void USART2_IRQHandler(void)
{
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    /* read DR, xQueueSendFromISR(hqRx, &byte, &xHigherPriorityTaskWoken); */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```