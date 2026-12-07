# USART2 NVIC Preemption Priority for FreeRTOS on STM32F4 (configPRIO_BITS = 4)

## 1. Allowed values

**Allowed preemption priorities: 5 through 15 (inclusive).**
**Forbidden: 0 through 4** — these are numerically lower (more urgent) than the FreeRTOS maximum syscall priority and may not call any `...FromISR()` API.

## 2. Why

### Mapping library → kernel priority

With 4 implemented priority bits (`configPRIO_BITS = 4`, values 0–15), the value written to the NVIC register is the priority number shifted up to fill the implemented bits. `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5` is expressed in "library" units (the same scale used by `HAL_NVIC_SetPriority`), and FreeRTOS shifts it:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( 5UL << (4UL) )  /* = 0x50 */
```

`5 << 4 = 80 = 0x50`, which is what actually gets written into the NVIC priority register bits.

### What the kernel does with it

FreeRTOS masks interrupts at `configMAX_SYSCALL_INTERRUPT_PRIORITY` (0x50) inside its critical sections (e.g., in `portENTER_CRITICAL` / when manipulating ready lists inside `xQueueSendFromISR`). By setting `BASEPRI` to 0x50, the Cortex-M core automatically masks **all interrupts with priority number ≥ 5** (numerically equal or lower urgency) while leaving priority 0–4 interrupts unmasked. This guarantees that an ISR of priority 5–15 can never preempt the kernel while the kernel is in a critical section — which is precisely the safety contract required for the `...FromISR()` APIs.

### Cortex-M convention

On Cortex-M, **numerically lower priority value = higher urgency/hardware priority**. Priority 0 is the most urgent; 15 (or 0xF0 with 4 bits) the least. So an ISR at priority 3 (register value 0x30) is *more* urgent than the kernel's mask level 0x50 and stays unmasked inside kernel critical sections.

### What goes wrong out of range

If a priority 0–4 ISR (e.g., 0x30) called `xQueueSendFromISR()`:

- It could preempt the kernel *while the kernel is inside a critical section* with BASEPRI set.
- Its queue manipulation would then race with the kernel's non-atomic list operations, corrupting ready lists / queue structures — silent memory corruption, lost wake-ups, or crashes.

The check lives in the port layer: `portASSERT_IF_INTERRUPT_PRIORITY_INVALID()`, invoked from the FromISR APIs via `vPortValidateInterruptPriority()`, which reads the active ISR number from `ICSR`, looks up its priority, and fires:

```c
configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
/* numerically >= : the ISR's priority number must not be lower
   (i.e., more urgent) than the BASEPRI mask level 0x50 */
```

The same function contains a second `configASSERT` covering **priority grouping**: it verifies that the AIRCR `PRIGROUP` field is set such that *all* implemented priority bits are preemption bits (no sub-priority bits), failing if the NVIC has been configured with any subpriority split. Both asserts are only compiled/active **if `configASSERT` is defined** by the application — the check is not inherently tied to "debug builds"; without a `configASSERT` definition there is simply no runtime check at all.

So a priority 0–4 ISR calling `xQueueSendFromISR()` trips this `configASSERT` (when defined) instead of silently corrupting the kernel.

## 3. NVIC priority grouping

FreeRTOS requires **all 4 bits for preemption priority and 0 bits for subpriority**:

```c
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);
```

- **Preemption priority** decides whether one ISR can preempt another (and how `BASEPRI` masking applies).
- **Subpriority** only decides ordering between *simultaneously pending* interrupts of the same preemption priority; it is never masked by BASEPRI and is essentially useless with FreeRTOS. The subpriority argument to `HAL_NVIC_SetPriority()` must therefore be **0**.

## 4. Recommended configuration call

```c
/* Grouping: 4 preemption bits, 0 subpriority bits (do once, e.g. in MX NVIC config) */
HAL_NVIC_SetPriorityGrouping(NVIC_PRIORITYGROUP_4);

/* USART2: preemption priority 5 (library scale), subpriority 0 */
HAL_NVIC_SetPriority(USART2_IRQn, 5, 0);
HAL_NVIC_EnableIRQ(USART2_IRQn);
```

Any preemption value 5–15 works; 5 is the conventional choice (most urgent level still safe to call `...FromISR()` APIs), giving USART2 the best responsiveness within the safe range.

## 5. Kernel interrupt priorities

- `configKERNEL_INTERRUPT_PRIORITY` and `configMAX_SYSCALL_INTERRUPT_PRIORITY` are **not** equal. By the conventional definition (STM32Cube `FreeRTOSConfig.h`):

  ```c
  #define configLIBRARY_LOWEST_INTERRUPT_PRIORITY         15
  #define configKERNEL_INTERRUPT_PRIORITY    ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )  /* 15 << 4 = 0xF0 */
  #define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) ) /* 5 << 4 = 0x50 */
  ```

  So the kernel priority is 0xF0 — the *least urgent* (numerically highest) level — not the 0x50 syscall level.
- In the standard FreeRTOS Cortex-M (ARM_CM4F) port, `xPortStartScheduler()` makes **PendSV and SysTick the lowest-priority interrupts**: historically both are written with `configKERNEL_INTERRUPT_PRIORITY` (0xF0), and current FreeRTOS-Kernel versions hardcode both to the lowest possible value (`portMIN_INTERRUPT_PRIORITY`, 255 → 0xF0 with 4 implemented bits). SysTick is *not* set to the max-syscall level in any version of the port; the port only requires that the kernel priority not be more urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY`.
- USART2 at priority 5 (0x50) therefore does **not** share a level with PendSV/SysTick (0xF0): it is *more urgent* than them, but still numerically ≥ the 0x50 BASEPRI mask level, so it is masked inside kernel critical sections and its FromISR calls are safe. It *can* still preempt PendSV/SysTick — which is harmless: a preempted PendSV simply stays pending until it can run, kernel data structures are only ever modified inside critical sections (where BASEPRI masks USART2), and SysTick at 0xF0 never preempts a FromISR handler.
- Could USART2 legally be set to the kernel's level (library priority 15 / 0xF0)? **Yes** — any priority from 5 to 15 is safe for FromISR calls, 15 included; it would then sit at the same (lowest) level as PendSV/SysTick, and equal-priority interrupts never preempt one another. It is legal, just less responsive, which is why 5 remains the conventional recommendation.
- ISR priorities 0–4 must still be reserved for interrupts that never touch FreeRTOS APIs (they are not masked by BASEPRI and always run).
