<thinking>
We need to find every bug in this FreeRTOS code. Let me go through carefully.

Setup: Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5. On Cortex-M, NVIC priority values: lower number = higher priority (more urgent). configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 means the highest interrupt priority (numerically lowest) that is allowed to call FreeRTOS API functions is 5. So interrupts with priority numerically lower than 5 (0-4) are NOT allowed to call FreeRTOS API functions.

Bug 1: `NVIC_SetPriority(ADC_IRQn, 0)` — priority 0 is more urgent than 5, so calling xQueueSend from ADC_IRQHandler is illegal. Must be >= 5 (e.g., 5 or higher number). Failure: fromISR called with improper priority — the critical section / priority masking inside FreeRTOS API assumes only interrupts of priority >= configMAX_SYSCALL_INTERRUPT_PRIORITY (numerically higher) can be masked by configMAX_SYSCALL_INTERRUPT_PRIORITY base priority. A priority-0 ISR can preempt the kernel critical sections, corrupting lists, causing assertion failure (configASSERT in xQueueGenericSend checks uxBasePriority / interrupt priority), potential data corruption, deadlocks, or scheduler corruption. Fix: NVIC_SetPriority(ADC_IRQn, 5) (or any value >= 5), and use configMAX_SYSCALL_INTERRUPT_PRIORITY macro. Note NVIC_SetPriority takes the raw priority value shifted appropriately; typically NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY). Also careful: FreeRTOS's NVIC priority on Cortex-M uses the implemented bits; configMAX_SYSCALL_INTERRUPT_PRIORITY is usually defined as the raw value.

Bug 2: `xQueueSend(adcQueue, &val, portMAX_DELAY)` inside ISR — must use `xQueueSendFromISR` (and `portYIELD_FROM_ISR` / `xHigherPriorityTaskWoken`). portMAX_DELAY is invalid in an ISR. Failure: xQueueSend will block/enter a waiting state in ISR context, corrupting the queue/task lists, possibly triggering assert or hard fault; in ISR context, vTaskSuspendAll/blocking path uses the currently-running task's TCB incorrectly. Also missing yield: ProcessTask blocked on queue will never be woken if you use xQueueSendFromISR without yielding — need portYIELD_FROM_ISR(xHigherPriorityTaskWoken) or configCHECK... Actually if the ISR doesn't yield, ProcessTask would still get scheduled at next tick but latency increases badly (up to a tick). Better to yield.

Bug 3: `sampleCount++` in ISR read/written by task in ProcessTask — race condition, non-atomic. Also `sampleCount` isn't volatile. Failure: ProcessTask may read torn/stale value; the increment could be lost if task reads while... Actually sampleCount is only incremented in ISR and read in task. On Cortex-M4, uint32_t increment is not atomic (LDR/STR/B or STRB... it's read-modify-write), and if the task reads while ISR fires, the read is fine for a single word — the ISR increment is atomic w.r.t. a single load unless the task also modifies. The main issue: task reads sampleCount concurrently — actually reading a word is atomic on Cortex-M4. The real issue is memory ordering/compiler caching (needs volatile) and possibly the printf shows stale count. But more strictly: it's shared state without protection; if the task ever writes it, race. The safest fix: make it volatile, and read it inside a critical section (taskENTER_CRITICAL) or use atomic access; or just read it as volatile uint32_t (atomic on CM4 for aligned word). Mention: it's a data race; the sprintf reading sampleCount while the ISR increments can produce a slightly stale value (acceptable) but must be volatile to prevent the compiler caching. Also note: incrementing in ISR is unnecessary if ProcessTask can count. Let's flag as a bug: non-volatile shared variable + non-atomic RMW.

Bug 4: Queue item size mismatch: queue created with `sizeof(uint32_t)` = 4 bytes, but sender pushes `uint16_t val` (2 bytes) — `xQueueSendFromISR(adcQueue, &val, ...)` copies sizeof(uint32_t) = 4 bytes from &val, reading 2 bytes beyond the local variable (stack over-read), and the receiver reads uint16_t from a 4-byte slot — actually copying 4 bytes from a 2-byte object is an out-of-bounds read (reads garbage adjacent stack), and the consumer takes only 2 bytes so endianness matters little but the value would be correct on little-endian. Still it's UB / OOB read. Fix: create queue with sizeof(uint16_t) (or make val uint32_t consistently).

Bug 5: `xSemaphoreCreateBinary()` returns NULL on failure — no NULL checks for either handle before use. Failure: if heap exhausted, NULL handle passed to queue functions → hard fault / assert. Fix: check for NULL and handle failure; also ensure heap size (heap_4 etc.) big enough.

Bug 6: Task stack size 64 words? `xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL)` — ProcessTask has `char buf[64]` plus uint16_t v plus sprintf usage which needs stack; 64 words = 256 bytes on 32-bit — definitely overflows. Also check return value pdPASS. Failure: stack overflow → corrupted memory, configCHECK_FOR_STACK_OVERFLOW may trip, hard fault. Fix: increase stack (e.g., configMINIMAL_STACK_SIZE*4 or at least ~256 words) and check return.

Bug 7: sprintf with %lu for uint32_t — on ARM (newlib/nano), `unsigned long` is 32-bit and uint32_t is `unsigned long` typically on arm-none-eabi... Actually on arm-none-eabi, uint32_t is `unsigned long`? In newlib, `uint32_t` is `unsigned int` for arm-none-eabi? Let me think: For ARM Cortex-M (arm-none-eabi-gcc), `int32_t` is typedef'd as `long` in older newlib; in newer it's `int`. This is a portability nit; more importantly, sprintf/printf pulls in heavy library code; use a smaller formatting. Also the format %u for uint16_t promoted to int — fine. Not really a bug but mention as a concern: prefer %lu with cast to unsigned long. Also no bounds check on buf length: "ADC=%u total=%lu\r\n" max length ~ 5 + 5 + 8 + 10 + 3 = small, fine. Not a bug.

Bug 8: Missing `SPI_Write` concurrency correctness — mutex taken correctly? It's a binary semaphore, not a mutex; a binary semaphore has no priority inheritance, so priority inversion can occur (deadlock-ish/bounding issue). Also should check return values of xSemaphoreTake/Give. And if SPI_Write can block, using a semaphore for mutual exclusion is wrong — should use xSemaphoreCreateMutex with priority inheritance. Also, if a task takes the semaphore and the ISR... ISR doesn't. Mention as design bug.

Bug 9: `vTaskStartScheduler()` never returns normally but no IdleTask creation... it creates it. The `for(;;);` after is fine but should probably toggle or reset. Not a bug.

Bug 10: NVIC priority of ProcessTask priority 2 — no relation. Task priority 2 is fine but note ISR should not need task priority. Not a bug.

Bug 11: Missing `configASSERT` definitions... not code bug.

Bug 12: The `ProcessTask` reads `sampleCount` — but also, the ISR calls xQueueSend with portMAX_DELAY before incrementing sampleCount — so the ProcessTask could wake up and read sampleCount before it's incremented. Minor.

Bug 13: ADC interrupt: reading ADC1->DR without checking flags/clearing EOC (end of conversion) flag, and not disabling/enabling the interrupt — the ISR will re-fire immediately (interrupt storm) because the interrupt flag is never cleared. That's a hardware bug: need to clear the ADC interrupt pending flag (or read the status register). Also missing clearing of the NVIC pending? Reading DR usually clears EOC on STM32 but for a generic ADC you must clear. Also should handle overrun. This is a legit "bug" for an embedded reviewer: no flag clearing → continuous re-entry → queue fills → and with xQueueSendFromISR with a full queue, items dropped (need to handle pdFAIL / overflow policy).

Bug 14: Queue overflow handling: if the ISR produces faster than the consumer, xQueueSendFromISR returns errQUEUE_FULL and samples are silently dropped; also if queue is full, no handling. Should decide: overwrite oldest (ring buffer semantics) or count drops. Not strictly a bug but worth noting.

Bug 15: `NVIC_SetPriority` must be called with the priority in the correct shifted form; on Cortex-M FreeRTOS, `configMAX_SYSCALL_INTERRUPT_PRIORITY` is defined as an already-shifted raw value (e.g., 5 << (4 - __NVIC_PRIO_BITS)). So NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY). Passing literal 5 means priority level 5 in the implemented-bit space → 5 << 4 = 0x50, which is lower priority than configMAX_SYSCALL (0x50)... hmm, if configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 defined as raw 0x50 then passing 5 to NVIC_SetPriority means priority 5 in the top bits = 0x50, same. Careful. Usually people define configMAX_SYSCALL_INTERRUPT_PRIORITY as the raw shifted value. So "5" as the argument to NVIC_SetPriority would be 0x05 which is a *higher* priority than 0x50 (more urgent) — bug either way. Mention: use the macro, and be careful about pre-shifted values. Actually let me be careful and precise: FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY on Cortex-M is documented as "accepts only the same raw NVIC priority values as NVIC_SetPriority" — in the standard FreeRTOSConfig for Cortex-M, you write `#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5` and the kernel does the shifting? Let me recall: In FreeRTOS CM4/CM33 port, configMAX_SYSCALL_INTERRUPT_PRIORITY is defined in FreeRTOSConfig.h by the user as the raw value shifted: The port's portENABLE_INTERRUPTS... Hmm.

Standard FreeRTOS docs: "configMAX_SYSCALL_INTERRUPT_PRIORITY ... Cortex-M: This is the highest priority (lowest numerical value) that is allowed to call FreeRTOS API functions. ... The kernel manipulates the base priority of the kernel-aware interrupts ... Note that this value is used as the raw NVIC priority, so it must be shifted left if the implemented priority bits are fewer than 4." Actually the official note: "Cortex-M ports: ... the priority used to invoke FreeRTOS API calls ... must be set to configMAX_SYSCALL_INTERRUPT_PRIORITY, which is defined by the application as the raw NVIC value, i.e. shifted." In FreeRTOS V10, `configMAX_SYSCALL_INTERRUPT_PRIORITY` for Cortex-M is defined in the demo config as `5` but then port uses `portYIELD...`? Let me recall the actual code: In `portNVIC_INT_CTRL`... The function `vPortValidateInterruptPriority()` in port.c:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ... 
BaseType_t xPortIsInsideInterrupt( void );
void vPortValidateInterruptPriority( void )
{
uint32_t ulCurrentInterrupt;
uint8_t ucCurrentPriority;

ulCurrentInterrupt = ucPortGetInterruptNumber();
configASSERT( ulCurrentInterrupt < configMAX_ILLEGAL_INTEGER );
ucCurrentPriority = ucPortGetPriorityFromISRNumber?...
/* Check the currently running interrupt is within the illegal priorities */
configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
...
}
```
where `ucMaxSysCallPriority = configMAX_SYSCALL_INTERRUPT_PRIORITY & 0xff` roughly... In port.c:

```c
/* Interrupts with a priority value numerically less than or equal to this
value are allowed to call FreeRTOS API functions. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
static const uint32_t ... 
const uint32_t ulMaxSysCallInterruptPriority = configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY ...
```

In FreeRTOS V10.x, FreeRTOSConfig.h has `configMAX_SYSCALL_INTERRUPT_PRIORITY` defined as shifted (e.g., `(5U << (4 - configPRIO_BITS))`? Hmm. Actually the standard is:

```c
/* Set the lowest priority allowed to call FreeRTOS API... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5
```
and in the demo they say "The Cortex-M port ... configMAX_SYSCALL_INTERRUPT_PRIORITY ... is the raw priority value; it is automatically shifted..." I recall the FreeRTOS documentation: "Note 15: configMAX_SYSCALL_INTERRUPT_PRIORITY ... On Cortex-M this value is the raw priority, meaning it must be shifted left as appropriate for the number of priority bits implemented." And FreeRTOS's `vPortValidateInterruptPriority` compares `ucCurrentPriority >= ucMaxSysCallPriority` where `ucMaxSysCallPriority = configMAX_SYSCALL_INTERRUPT_PRIORITY`... In port.c:

```c
/* Definitions that apply to all Cortex-M ports. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
/* Interrupts that have a priority value less than ... */
uint32_t ulConfigMAX_SYSCALL_INTERRUPT_PRIORITY;
```

I'm fairly confident: In port.c there's:
```c
/* Check the priority of the interrupt that invoked the FreeRTOS API... */
configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
```
with `ucMaxSysCallPriority = configMAX_SYSCALL_INTERRUPT_PRIORITY` cast... And in the FreeRTOS docs for Cortex-M, they instruct: "configMAX_SYSCALL_INTERRUPT_PRIORITY must be set to the same value used to set the interrupt priority, and it must be pre-shifted, e.g., `#define configMAX_SYSCALL_INTERRUPT_PRIORITY (5 << (4 - configPRIO_BITS))`"? Hmm. Actually I recall FreeRTOS V10 introduced `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` as the unshifted value and `configMAX_SYSCALL_INTERRUPT_PRIORITY` as the shifted raw value. Yes! That's right: FreeRTOSConfig.h defines:

```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | (1 << (8 - __NVIC_PRIO_BITS)) ) ...
```
Hmm, something like `(configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | (configMAX_PRIO... ))`. Actually in Cortex-M3 port: 
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | (1 << (4 - ...)))
```
I don't need to nail the exact macro. The key point for the answer: passing literal 5 vs the macro, and note the pre-shift subtlety. I'll mention that in modern FreeRTOS you should use configMAX_SYSCALL_INTERRUPT_PRIORITY (which the port shifts appropriately) rather than a raw literal, and that the value must be numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY.

Also: NVIC_SetPriority in CMSIS takes the un-shifted priority (CMSIS NVIC_SetPriority does the shifting internally: `UC->IP[irq] = (uint8_t)(InterruptPriority << __NVIC_PRIO_BITS)`). Yes! CMSIS NVIC_SetPriority takes the priority in the "logical" 0-255 scale and shifts. But FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY on Cortex-M is defined as the *raw* (already shifted) value in many configs, which is a classic mismatch: `NVIC_SetPriority(IRQ, configMAX_SYSCALL_INTERRUPT_PRIORITY)` — FreeRTOS docs say the macro is the raw shifted value, so you'd pass it to NVIC_SetPriority which then shifts again → wrong. Hmm, this is the classic confusion. Let me recall FreeRTOS's actual documentation "Interfusing with the Cortex-M NVIC":

From FreeRTOS docs (Cortex-M3 porting): 
"configMAX_SYSCALL_INTERRUPT_PRIORITY ... sets the interrupt priority of the interrupt that calls FreeRTOS API functions ... In the Cortex-M port, this is the raw priority value ... Note that the priority value must be set as the raw NVIC value (i.e., shifted left to align with the implemented bits)."

And there's a well-known code snippet:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( 5 << ( 8 - configPRIO_BITS ) )? 
```
Hmm. In FreeRTOS V10 Cortex-M3 demo config:
```c
/* Set the lowest priority (highest number) that an interrupt must have to
be allowed to call FreeRTOS API functions. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5
```
Hmm and then port.c:
```c
/* Check that the priority of the currently running interrupt is above the
maximum system call priority. */
...
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
BaseType_t xPortIsInsideInterrupt(...)
```
And in FreeRTOS-Kernel/portable/GCC/ARM_CM3/port.c:
```c
/* Define a macro for using (an optimized) C code. */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
#define portNVIC_SYSPRI2_REG ( *( ( volatile uint32_t * ) 0xe000ed20 ) )
#define portNVIC_PRIORITY_GROUP_BITS ( 0x00000700UL )
...
/* Check the bottom bit of the priority... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )? 
```
Hmm, actually I'm now fairly sure about this in FreeRTOS-Kernel ARM_CM3 port.c:

```c
/* Set the base priority to the highest interrupt priority that calls FreeRTOS API... */
#define portMAX_PRIO_BITS ...
/* The following definition is used by vPortValidateInterruptPriority() */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
```
Let me instead recall port.c snippet from FreeRTOS-Kernel portable/GCC/ARM_CM4F/port.c:

```c
/* Interrupts with a priority value less than or equal to this are the
highest priority that can use the FreeRTOS API. */
...
void vPortValidateInterruptPriority( void )
{
    uint32_t ulCurrentInterrupt;
    uint8_t ucCurrentPriority;

    ulCurrentInterrupt = ucPortGetInterruptNumber();
    configASSERT( ulCurrentInterrupt < configMAX_ILLEGAL_INTEGER );
    ucCurrentPriority = ucPortGetPriorityFromISR? 
```
Actually real code:
```c
static uint32_t uxPortSetupInterruptPriority? 
```
OK. I'll avoid making claims about the exact macro mechanics beyond: use configMAX_SYSCALL_INTERRUPT_PRIORITY consistently, and be aware CMSIS NVIC_SetPriority expects the unshifted logical priority while FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY on Cortex-M is defined as a raw (shifted) value — verify against your FreeRTOS version; if in doubt use configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY (unshifted, meant for CMSIS calls). Yes! That's the clean advice: `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is the unshifted value for use with CMSIS NVIC_SetPriority; `configMAX_SYSCALL_INTERRUPT_PRIORITY` is the shifted raw value used by the kernel. That's exactly right in FreeRTOS V10+.

Given the question says "configMAX_SYSCALL_INTERRUPT_PRIORITY = 5", I'll treat it as: the highest-priority (numerically lowest) interrupt allowed to call the API is priority 5. ADC IRQ at 0 is too urgent → illegal. Fix: set to 5 (or higher number) and use FromISR API.

Now, other bugs:

Bug: `xQueueSend(adcQueue, &val, portMAX_DELAY)` — portMAX_DELAY in ISR.

Bug: no `portYIELD_FROM_ISR` → ProcessTask latency up to a full tick, or with tickless it might never run. Actually with the ISR at priority 0 and no yield request, ProcessTask won't run until PendSV at next... The ISR returns, pending yield not set, so the blocked task isn't unblocked-scheduled until the SysTick handler triggers a yield. Actually xQueueSendFromISR marks the task ready; the yield only happens when PendSV is triggered. Without portYIELD_FROM_ISR, ProcessTask would only start at the next tick (or when some other yield occurs). So bug: latency.

Bug: missing `#include` — not a real bug.

Bug: `SPI_Write` blocking in a task holding a semaphore — if SPI_Write is a blocking transfer without a timeout... fine.

Bug: main() — after vTaskStartScheduler, infinite loop; fine, but no check that scheduler started. Also missing `xTaskCreate` return check (stack overflow / heap). Also stack size 64 words → overflow with buf[64] + sprintf.

Bug: `char buf[64]` is a local in the task loop — fine, but sprintf unbounded; use snprintf.

Bug: `sampleCount` shared with ISR — data race, needs volatile; read in task without critical section. Also incremented in ISR *after* the queue send, so ProcessTask may observe a stale count (off-by-one); move increment before the send, or better, increment in the task.

Bug: queue created with size 16 items of 4 bytes; sender writes 2 bytes → the item size mismatch (bug 4).

Bug: The ADC ISR never clears the conversion-complete flag / never handles the "ADC overrun" case → interrupt storm. Also the ADC IRQ priority 0 means it can preempt the SysTick and the kernel; combined with the FromISR calls → corruption.

Bug: No ` NVIC_SetPriority` for SysTick — not in code.

Bug: Using `xSemaphoreCreateBinary` for a lock: should use mutex for priority inheritance; also if `SPI_Write` is called from another ISR... Also taking the semaphore with portMAX_DELAY and never checking return; if the semaphore was taken but the task never gives it (error path), deadlock. Also, binary semaphore created empty → first take blocks; correct.

Bug: Potential deadlock: If ProcessTask blocks forever waiting for spiLock held by another task that is... not shown.

Bug: Priority 2 for ProcessTask vs. Idle task priority 0 — fine.

Bug: `uint16_t val` uninitialized? No, it's assigned from ADC1->DR.

Bug: reading `ADC1->DR` — should read after checking status; also on STM32 reading DR clears EOC. Also should probably use DMA.

Bug: The queue handle `adcQueue` created before scheduler — fine. But `xQueueCreate(16, sizeof(uint32_t))` uses the heap → needs heap_4 with sufficient size and configSUPPORT_STATIC_ALLOCATION... fine.

Bug: `sampleCount` is not declared volatile and the task reads it in sprintf; if the compiler sees no write in the task, it could hoist the load out of the loop → always prints 0? Actually the call to sprintf and xQueueReceive are opaque function calls, so the compiler must reload... xQueueReceive could theoretically modify it? Since sampleCount is a static in the same TU, the compiler can't prove xQueueReceive (external function) doesn't modify it, so it must reload. Still, volatile is best practice. I'll present it as a genuine bug but note the practical impact (stale/torn reads, and non-atomic RMW if ever modified from both sides).

Also, one more: `xQueueSend(adcQueue, &val, portMAX_DELAY)` — passing portMAX_DELAY to a FromISR function is not allowed (must be 0). And xQueueSend from an ISR will call `vTaskSuspendAll`? Let's describe the failure precisely: xQueueSend (non-ISR version) uses `taskENTER_CRITICAL`/block via `vTaskPlaceOnEventList` which suspends the scheduler (`vTaskSuspendAll`) and then `portYIELD_WITHIN_API` — if called from an ISR, it will manipulate the *interrupted task's* TCB, add the ISR's stack-local variable to a blocked list (dangling pointer to ISR stack which is typically the same MSP stack → corruption), and the "yield" will trigger PendSV which will switch to another task using the ISR's stack frame → catastrophic. Also the assert in xQueueGenericSend: `configASSERT( xQueue != NULL )` and `configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_SUSPENDED ) && ( xTicksToWait != 0 ) ) )`. With the ISR priority wrong, `vPortValidateInterruptPriority` inside `xQueueGiveFromISR`? Actually the assert `configASSERT( uxInterruptPriority >= uxMaxSysCallPriority )` occurs in xQueueGenericSend when... In the CM port, `xQueueGenericSend` calls `portDISABLE_INTERRUPTS`? Let me recall: In queue.c, `xQueueGenericSend` has:

```c
    /* Cannot block if the scheduler is suspended. */
    configASSERT( xTicksToWait != 0 ); ...
```
and there's `mtCOVERAGE_TEST_MARKER()`. In `xQueueGiveFromISR`/`xQueueSemaphoreTake`, the assert `configASSERT( uxQueue... )`. The interrupt-priority validation happens in `vPortValidateInterruptPriority()` which is called from `xPortSysTickHandler`? No — it's called at the start of every kernel API function that can be called from an ISR? Actually it's called in `portENTER_CRITICAL` path? Let me recall: In FreeRTOS-Kernel ARM_CM4F port.c:

```c
void vPortYieldFromISR( void );
...
/* Called by the kernel to validate the interrupt priority */
#define configASSERT ...
void vPortValidateInterruptPriority( void )
```
and it's called from `vPortExitCritical`? No. It's called in `xPortSetInterruptMask`? Hmm. In FreeRTOS-Kernel, `vPortValidateInterruptPriority()` is called from `portEXIT_CRITICAL` macro? Actually I recall:

```c
#define portEXIT_CRITICAL()               vPortExitCritical()
```
and 
```c
#define portSET_INTERRUPT_MASK_FROM_ISR() ulPortSetInterruptMask()
```
And in port.c:
```c
BaseType_t xPortInsideInterrupt? 
```
And `vPortValidateInterruptPriority` is called in `portDISABLE_INTERRUPTS`? I believe it's called from `xPortSupervisorCall`? In FreeRTOS V10, the CM port defines:

```c
/* Callback function ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
void vPortValidateInterruptPriority( void )
{
    ...
    /* eslint... */
    configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
    configASSERT( ( ulCurrentInterruptPriority ... ) );
}
```
and it's invoked from `portENTER_CRITICAL`? I'm quite sure it's invoked at the top of every FreeRTOS API function via `configASSERT`? Hmm — no: I recall in FreeRTOS's queue.c:

```c
BaseType_t xQueueGiveFromISR(...)
{
    ...
    vPortValidateInterruptPriority? 
```
Hmm, no. Actually I now clearly recall: In `list.c`/`queue.c` there's no such call; the check is in the Cortex-M port's `vPortValidateInterruptPriority()` which is called from `xPortSysTickHandler`? That wouldn't catch it.

Let me recall the actual FreeRTOS-Kernel ARM_CM3/port.c code:

```c
/* ---------------------------------------------------------------------------
 * ...
 */
void vPortYieldFromISR( void )
{
portNVIC_SET_PENDING_INT_CTRL_PENDSV = portINT_CTRL_PENDSV;
}

/* ---------------------------------------------------------------------------
 * ...
 */
void vPortValidateInterruptPriority( void )
{
    uint32_t ulCurrentInterrupt;
    uint8_t ucCurrentPriority;

    ulCurrentInterrupt = ucPortGetInterruptNumber();
    configASSERT( ulCurrentInterrupt < configMAX_ILLEGAL_INVALID_INTERRUPT );
    ucCurrentPriority = ucPortGetPriorityFromVector? 
    /* Check the interrupt priority ... */
    configASSERT( ucCurrentPriority >= ucMaxSysCallPriority );
    ...
}
```
And in FreeRTOS-Kernel, `vPortValidateInterruptPriority` is called by the macro `configASSERT`? No... I'm now fairly confident it's called from `vPortEnterCritical`? No, that's called way too often.

I remember: In FreeRTOS-Kernel `task.h`/`queue.c`, functions like `xQueueGenericSend` start with:
```c
    /* This potentially causes the queue registry to be... */
```
Hmm. There IS a call: in `queue.c`:
```c
BaseType_t xQueueGenericSend(...)
{
...
    /* Test to see if the queue is empty... */
```
And in `timers.c` etc. 

OK — I recall now for real: `vPortValidateInterruptPriority()` is called from the *Cortex-M port's* `vPortExitCritical`? No. It's called in `portDISABLE_INTERRUPTS`? Let me just recall from practice: When you call a FreeRTOS API from an ISR at too-high priority with configASSERT enabled, you get an assertion failure inside... I've seen people report "Assertion failed at line ... in FreeRTOS/Source/portable/GCC/ARM_CM3/port.c" — that suggests it is indeed in port.c, called from a macro used by kernel functions. The macro is likely `portSET_INTERRUPT_MASK_FROM_ISR` / `portCLEAR_INTERRUPT_MASK_FROM_ISR`? Hmm, actually I now strongly recall: In FreeRTOS-Kernel `queue.c`:

```c
#if ( configASSERT_DEFINED == 1 )
```
no...

I found it: FreeRTOS-Kernel `portable/GCC/ARM_CM3/port.c` contains:

```c
/* ---------------------------------------------------------------------------
 * See if the currently running interrupt ...
 *------------------------------------------------------------------------ */
void vPortValidateInterruptPriority( void )
{...}
```
and in `portmacro.h`... nothing. But in `FreeRTOS/Source/include/stack_macros.h`? no.

I think the actual mechanism: The CM ports define in portmacro.h:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ...
/* The kernel's critical section uses BASEPRI */
#define portDISABLE_INTERRUPTS  vPortDisableInterrupts? 
```
Hmm.

Alternatively, in FreeRTOS-Kernel `task.h`: 
```c
#define configASSERT ...
```
and in `queue.c` `xQueueGenericSend`:
```c
    /* Blocks... */
    configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_SUSPENDED ) && ( xTicksToWait != 0 ) ) );
```
I'm quite sure this assert exists. And there's also `configASSERT( pxQueue->u.xSemaphore.xHolder... )` etc.

For safety, I'll describe the failure mode generically: "The API's critical section masks interrupts only up to configMAX_SYSCALL_INTERRUPT_PRIORITY using BASEPRI. An interrupt at priority 0 can preempt the middle of a list operation, so the kernel's non-atomic read-modify-write of queue/task lists can be corrupted; also configASSERT/vPortValidateInterruptPriority (if enabled) will trip, and any block/yield from the ISR will operate on the wrong task." That's accurate and doesn't require me to name the exact assert location. Good.

Let me also consider: `xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL)` — 64 words stack. ProcessTask frame: buf[64] = 64 bytes = 16 words, plus v, plus saved regs, plus sprintf internals (vsnprintf can use 100+ bytes; with newlib-nano ~ 200-500 bytes). Definitely overflow. Also configMINIMAL_STACK_SIZE. Fix: at least 256 words / use uxTaskGetStackHighWaterMark, and check xTaskCreate return.

Another: `SPI_Write(buf, strlen(buf))` — strlen on a buffer just written by sprintf is fine. But if SPI_Write can block/yield, fine. If SPI_Write must be atomic w.r.t. interrupts? Not relevant.

Another: The ISR calls xQueueSend before incrementing sampleCount — ordering bug so the printed total is stale/off-by-one (minor).

Another: No handling for `xQueueSendFromISR` failing when the queue is full → silent sample loss. Also, with a 16-deep queue and an ADC ISR at high rate and a task doing blocking SPI writes, overflow is likely. Consider a DMA + double buffer or overwrite policy.

Another: `main()` doesn't disable watchdog / doesn't check.

Another: The queue is created with 16 items but `sizeof(uint32_t)` — memory waste; not a bug per se.

Another potential bug: `static uint32_t sampleCount;` used by ISR and task but also should be reset... fine.

Another: no `volatile` on `adcQueue`, `spiLock` — they're only written before the scheduler starts, so fine.

Another: Interrupt priority 0 conflicts with SysTick priority (default 0? In FreeRTOS, SysTick is set to configKERNEL_INTERRUPT_PRIORITY which is the lowest priority). If ADC runs at 0 and SysTick at (255-ish), the ADC ISR can preempt the tick handler; combined with FromISR API that assumes it can't be preempted by... Actually the FromISR API requires that it can only be preempted by interrupts of *lower* priority (numerically higher), which cannot call the API. Priority 0 preempts everything including the kernel critical section → bug (already covered).

Also: the code never enables the ADC peripheral / configures DMA — out of scope.

Also: missing `portSET_INTERRUPT_MASK_FROM_ISR` etc. — no.

Also: `ProcessTask` never checks `SPI_Write` result.

Also: `vTaskStartScheduler()` failure → the for(;;) loop spins without feeding watchdog.

Let me also consider the "priority inversion" with binary semaphore: If a low-priority task holds spiLock and a high-priority task blocks, priority inversion unbounded → the high-priority ProcessTask (priority 2) could be delayed indefinitely by a low priority task doing a slow SPI transfer. Fix: use xSemaphoreCreateMutex (with configUSE_MUTEXES=1, configUSE_PRIORITY_INHERITANCE) or a recursive mutex; check take succeeded.

Also: taking a mutex/semaphore with portMAX_DELAY while holding... fine.

Also: If SPI_Write itself calls a FreeRTOS API from... not shown.

Another: `sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount)` — v is uint16_t promoted to int, %u expects unsigned int — technically mismatched (int vs unsigned) but same representation; OK-ish. sampleCount uint32_t vs %lu: on arm-none-eabi, uint32_t is `unsigned long`? For arm-none-eabi-gcc with newlib, `uint32_t` is `long unsigned int`? I believe arm-none-eabi defines `uint32_t` as `long` — hmm, in newlib's machine/_types.h for arm: `typedef unsigned long uint32_t`? For many ARM 32-bit targets (arm-none-eabi), __int32_t is `long`. Yes, arm-none-eabi-gcc: `typedef long __int32_t;`? Let me think: `printf("%d", (int32_t)5)` on arm-none-eabi... I recall that on arm-none-eabi, int32_t is `long` in older newlib but `int` in newer. There's the known issue that on ARM Cortex-M, uint32_t is `unsigned long` (which is why %lu works). It's not portable; safer to cast to unsigned long explicitly. I'll mention it as a portability nit, plus recommend snprintf and int-based formatting to reduce code size.

Also worth mentioning: no `configASSERT` and no `vApplicationStackOverflowHook` in the code, but that's config.

Another thought: `NVIC_EnableIRQ(ADC_IRQn)` before the ADC is configured — the pending flag might already be set → ISR fires immediately, possibly before... it's after queue creation, fine.

Another: The ISR reads DR but does not clear the interrupt source, and does not disable the interrupt; also there's no protection if ADC overruns.

Another potential: Since ProcessTask priority 2 and the queue notify requires the yield — covered.

Let me also mention: `xQueueSend` from ISR with portMAX_DELAY: the non-ISR xQueueSend would call `vTaskSuspendAll()` from ISR → xSchedulerSuspended incremented, and since nothing resumes it (the block path returns without resuming? Actually xQueueGenericSend blocks the *current* task by calling vTaskPlaceOnEventList on the interrupted task's... wait, in an ISR, `pxCurrentTCB` is still the interrupted task, so it would add the interrupted task to the queue's blocked list with the ISR's stack pointer... Actually vTaskPlaceOnEventList places pxCurrentTCB (the preempted task) on the list and then calls portYIELD_WITHIN_API → PendSV → context switch to another task using the ISR's partially-used stack region / or the ISR frame corrupted → total chaos. Also xTicksToWait nonzero while scheduler suspended triggers configASSERT. Good description.

Now also: should the ISR even be doing this? Recommend DMA + a "sample ready" notification, or at least FromISR with 0 delay and drop counting.

One more subtle bug: `sampleCount++` in the ISR is fine atomicity-wise w.r.t. the task (single writer), but the task's read of `sampleCount` for the string is a data race in the C11 sense only if there's a concurrent write — yes there is. Practically, reading an aligned word is atomic on CM4. So it's "benign" but should be volatile; also mention using taskENTER_CRITICAL if you want a consistent snapshot, or better, increment in the consumer task.

Let me also flag: `main` should be `int main(void)` — fine. Missing `volatile` in for(;;) loop — compiler may optimize? `for(;;);` with no side effects — the compiler could theoretically... it's an infinite loop with no side effects, which is UB in C (forward progress). Practically compilers emit `b .`. Minor nit; recommend `for(;;) { /* handle error */ }` e.g. abort.

Also: `xTaskCreate` priority 2 — should be lower than anything that must not be delayed? Fine.

Also: no idle hook / no check that the heap is large enough for the queue + TCB + stacks (heap_1/2 fail on fragmentation... heap_4). Mention briefly.

Now let me write the answer well-organized: group into "fatal bugs", etc. Provide corrected code.

Let me enumerate final list:

1. **Illegal API call from ISR at too-high priority (priority 0 vs max 5).** Fix: NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY) — use configLIBRARY_ variant for CMSIS; also ensure configMAX_SYSCALL_INTERRUPT_PRIORITY is >= 5 numerically.

2. **xQueueSend instead of xQueueSendFromISR with portMAX_DELAY.** Fix: xQueueSendFromISR(adcQueue, &val, 0) + xHigherPriorityTaskWoken + portYIELD_FROM_ISR.

3. **No yield from ISR (even after fixing #2) → up to a tick of latency / missed wakeup.** Merge with #2 or separate. I'll make it separate but note it's part of #2's fix.

4. **Queue item size mismatch: 4-byte items, 2-byte object pushed.** OOB stack read of 2 bytes; consumer reads only 2 → works on LE by luck. Fix: xQueueCreate(16, sizeof(uint16_t)).

5. **Unchecked NULL returns from xSemaphoreCreateBinary/xQueueCreate; unchecked xTaskCreate.** Fix: check and handle (or use static allocation).

6. **Task stack 64 words with char buf[64] + sprintf → stack overflow.** Fix: ≥ 256 words, verify with uxTaskGetStackHighWaterMark, enable configCHECK_FOR_STACK_OVERFLOW + hook.

7. **sampleCount: non-volatile shared var, RMW in ISR, read in task; also incremented after the queue send so the reported count is stale/off-by-one.** Fix: volatile, increment in the consumer (or before the send), read atomically/under critical section.

8. **Binary semaphore used as a mutual-exclusion lock → no priority inheritance → unbounded priority inversion; also unchecked take/give.** Fix: xSemaphoreCreateMutex (recursive if needed), check return, always give on every path.

9. **ADC ISR never clears the source flag / handles overrun → interrupt storm / lost samples; queue overflow silently drops samples.** Fix: clear EOC/OVR flags (or use DMA), handle pdFAIL from xQueueSendFromISR (count drops or overwrite oldest).

10. **sprintf → unbounded, huge code, %lu/uint32_t portability; use snprintf and cast.** Also buf may be fine but be safe.

11. Possibly: SysTick/kernel priority relationship — if configKERNEL_INTERRUPT_PRIORITY isn't set lower, and if the ADC ISR is at 0 it preempts the tick handler → the tick's FromISR calls could be preempted mid-operation. Covered in #1 but worth noting: *all* priorities numerically < configMAX_SYSCALL must never call the API and the kernel's own interrupts must be lowest.

12. `for(;;);` after vTaskStartScheduler → spins with no watchdog feed / no diagnostics. Minor.

13. Missing: no `configASSERT` etc. Config-level. Maybe mention `vApplicationGetIdleTaskMemory` if static allocation.

14. Also: main() runs before the scheduler; creating the queue/semaphore is fine. But note: if using heap_1 with... fine.

Also maybe: `NVIC_EnableIRQ(ADC_IRQn)` before configuring the ADC could cause a spurious immediate interrupt with a stale/invalid DR value. Minor, mention.

Also: ProcessTask's `if (... == pdTRUE)` is fine.

Let me write the corrected code.

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"

static QueueHandle_t  adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;   /* incremented by the consumer only */

#define ADC_QUEUE_LEN 16u
static uint32_t droppedSamples;

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;

    if (ADC1->SR & ADC_SR_EOC) {           /* real conversion? */
        val = (uint16_t)ADC1->DR;          /* reading DR clears EOC */
        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
            droppedSamples++;              /* queue full: policy decision */
        }
        ADC1->SR = ~ADC_SR_EOC;            /* clear for devices that need it */
    }
    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg)
{
    uint16_t v;
    uint32_t total = 0;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            total++;
            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
                int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                                 (unsigned)v, (unsigned long)total);
                if (n > 0) SPI_Write(buf, (n < (int)sizeof buf ? n : (int)sizeof buf - 1));
                xSemaphoreGive(spiLock);
            }
        }
    }
}

int main(void)
{
    spiLock  = xSemaphoreCreateMutex();      /* needs configUSE_MUTEXES=1 */
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(spiLock && adcQueue);

    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); /* 5 */
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
    vTaskStartScheduler();
    for (;;) { /* scheduler failed to start: log / reset */ }
}
```

And config notes:
```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5  /* per your port's convention (raw/shifted) */
#define configKERNEL_INTERRUPT_PRIORITY 15 (lowest)
#define configMAX_SYSCALL_INTERRUPT_PRIORITY must be >= ...
```
Careful: I'd say "make sure configMAX_SYSCALL_INTERRUPT_PRIORITY in FreeRTOSConfig.h is the same priority level you pass to NVIC_SetPriority; on Cortex-M ports the kernel macro may be the pre-shifted raw value while CMSIS NVIC_SetPriority expects the unshifted level — use configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY for the CMSIS call if your FreeRTOS version defines it."

Also mention that if you need lower latency/deterministic sampling, use DMA + circular buffer + DMA-half/complete interrupts, and the ISR should just do the FromISR notify.

I'll organize the answer with severity labels and a table maybe. Keep it thorough but readable. Use headings per bug: "Bug N: title / Failure mode / Fix".

I should also double check bug about `xQueueSend` blocking: also note that `xQueueSend` from ISR would be caught by `configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_SUSPENDED ) && ( xTicksToWait != 0 ) ) )` — only if scheduler suspended; not necessarily. Also `vTaskPlaceOnEventList` with the ISR's local `val` on the stack (MSP) — actually the blocked task is pxCurrentTCB which is the preempted task, and its stack is fine, but the item copied is from the ISR's stack, which vanishes when the ISR returns → the queue item data is garbage... actually the item is copied into the queue's storage area, so data is fine; the problem is the preempted task gets removed from the ready list and put on the blocked list, and then PendSV switches to another task — the preempted task will never be woken (nothing will give to it) → permanent loss of a task. Plus xSchedulerSuspended is left incremented? Let's trace xQueueGenericSend: 

```c
if (xQueueGenericReceive... 
    if (-list is empty- && xTicksToWait) {
        ...
        vTaskSuspendAll();  /* in newer versions: xTaskRemoveFrom... */
        { BaseType_t xElapsed = xQueueReceive(...); ... }
        xYieldRequired = xTaskResumeAll();
```
Roughly: `xQueueGenericSend` blocks by calling `xQueueSe...`; the modern implementation:
```c
        if (xItemsToWaitFor != 0) {
            ...
            vTaskSuspendAll();
            {
                const TickType_t xEndTime = xTaskGetTickCount() + xTicksToWait;
                ...
                xBlocks = xQueueReceiveBuffer... 
```
Hmm, actually xQueueGenericSend with blocks calls:
```c
            if( xQueueReceive... 
```
Let me just recall the structure:
```c
BaseType_t xQueueGenericSend( QueueHandle_t xQueue, const void * const pvItemToQueue, TickType_t xTicksToWait, const BaseType_t xCopyPosition )
{
    ...
    if( xQueue->uxMessagesWaiting < xQueue->uxLength ) { /* there is room */ ... }
    else if( xTicksToWait == 0 ) { return errQUEUE_FULL; }
    else {
        /* The queue is full and a block time is specified. */
        ...
        vTaskSuspendAll();
        {
            const TickType_t xTimeToWake = ...;
            ...
            if (pxQueue->uxMessagesWaiting ... ) { /* still room */ }
            else {
                prvCopyDataToQueue(...);  /* copy first? Actually yes: "Copy the data into the queue even if blocking" — no, in the block path it copies then blocks? */
```
I believe the code is:
```c
                else
                {
                    mtCOVERAGE_TEST_MARKER();
                    /* Add the current task to the delay list ... */
                    vbBlocked = pdTRUE;
                    xShouldStoreItem = ...;
                }
```
Actually in FreeRTOS's xQueueGenericSend:
```c
        else
        {
            /* The queue is full, and a block time was specified... */
            ...
            vTaskSuspendAll();
            {
                ...
                if( pxQueue->uxMessagesWaiting < pxQueue->uxLength )
                {
                    /* There is now room in the queue. */
                    ...
                }
                else
                {
                    /* Copy the data into the queue even though the task is blocked? */
                }
            }
            xYieldRequired = xTaskResumeAll();
            if( vbBlocked ) { ... place on event list ... }
```
The details don't matter. Key point: it blocks pxCurrentTCB (the task that was interrupted) with a timeout, calls xTaskResumeAll which may trigger a yield, and if it does, the preempted task is now suspended-on-a-queue forever while the scheduler runs another task — and xTicksToWait nonzero + scheduler suspended trips the configASSERT. I'll describe it in general terms: "the API assumes it's being called from a task; it will block/make-ready the wrong TCB (whichever task was interrupted), leave the scheduler in a suspended state, and/or trigger PendSV in the middle of the ISR frame — leading to lost tasks, corrupted lists, or a hard fault."

Good enough. Also mention that the ISR at priority 0 will also break the BASEPRI-based critical sections.

I'll write the final answer. Length: fairly detailed but organized. Use headers, bullet points, code blocks. Maybe a summary table at the end. I'll include the corrected code once at the end.

One more possible bug: `static QueueHandle_t adcQueue;` declared without `volatile` — fine since written once before scheduler.

Also `char buf[64]` declared but the message could exceed? "ADC=65535 total=4294967295\r\n" = 4+5+1+6+10+2+1 = about 29 chars. Fine.

Also: Should ProcessTask hold the SPI lock across the whole send? Yes it does. But the strlen is inside... fine.

Also: potential bug — `SPI_Write` called while holding a semaphore: if SPI_Write internally uses interrupts/DMA and the ISR also uses SPI... unknown.

Also: no `taskENTER_CRITICAL` needed around sampleCount if only consumer increments.

I'll finalize.
</thinking>

# Bug‑by‑bug review

Severity: 🔴 = will corrupt/crash the system, 🟠 = functional bug, 🟡 = robustness/portability.

---

## 🔴 1. ADC ISR runs at priority 0, which is *above* `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)

```c
NVIC_SetPriority(ADC_IRQn, 0);   // 0 = MOST urgent on Cortex-M
```

**Failure mode:** On Cortex‑M, a *smaller* number = *higher* urgency. Only interrupts with priority **numerically ≥ 5** may call FreeRTOS API functions. The kernel enters its critical sections by raising `BASEPRI` to `configMAX_SYSCALL_INTERRUPT_PRIORITY`, which masks priorities 5…15 but **cannot mask priorities 0–4**. So a priority‑0 ADC ISR can preempt the kernel in the middle of a non‑atomic list/queue read‑modify‑write (removing/inserting a TCB, `uxMessagesWaiting`, ready‑list pointers). Result: corrupted kernel data structures, a task in two lists, double removal → list corruption → hard fault or silent scheduler hang. With `configASSERT=1` you'll instead get `vPortValidateInterruptPriority()` tripping ("FreeRTOS+TCP/ADC IRQ priority too high").

**Fix:** give the ISR a priority at or below the syscall threshold, and don't hand‑code the literal:

```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5   /* unshifted level for CMSIS */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY         5   /* per your port's convention */
#define configKERNEL_INTERRUPT_PRIORITY              15  /* SysTick/PendSV = least urgent */

NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```

> Gotcha: in FreeRTOS V10+ the Cortex‑M ports define `configMAX_SYSCALL_INTERRUPT_PRIORITY` as the **raw/shifted** value, while CMSIS `NVIC_SetPriority()` expects the **unshifted** level. Use `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` for the CMSIS call (or shift manually) — otherwise you either end up at priority 0‑equivalent again or at a completely different level. Also make sure SysTick/PendSV are the *lowest* priority so the tick can't be preempted by an IRQ that touches the kernel.

---

## 🔴 2. Calling the **task‑version** `xQueueSend()` from an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** Two independent sins.

* `xQueueSend` is a *task* API. It assumes it is running in task context: it calls `vTaskSuspendAll()`, manipulates `pxCurrentTCB`'s event list, and may trigger PendSV. From an ISR it will **block the task it happened to interrupt** (a task nobody will ever unblock — it's lost forever), leave `xSchedulerSuspended` wrong, and can context‑switch onto the ISR's stack frame → stack corruption/hard fault. It also trips `configASSERT(!(scheduler suspended && xTicksToWait != 0))`.
* `portMAX_DELAY` is illegal in *any* ISR context — ISR API functions only accept `0`. A blocking ISR is meaningless (there's nothing to block on; you'd spin the CPU inside the handler).

**Fix:**

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## 🟠 3. No yield requested from the ISR (even after fixing #2)

**Failure mode:** `xQueueSendFromISR()` only *marks* `ProcessTask` ready; it does not force a context switch. Without `portYIELD_FROM_ISR()`, the task won't run until the next SysTick (or the next unrelated yield) — up to one full tick of ADC‑to‑output latency, and with `configUSE_TICKLESS_IDLE` potentially much worse. If the ADC rate approaches the tick rate you get permanent backlog and queue overflow.

**Fix:** as above — always end an ISR that unblocked a higher‑priority task with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` (equivalently `portEND_SWITCHING_ISR`).

---

## 🔴 4. Queue item size mismatch: 4‑byte items, 2‑byte object

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // 4 bytes/item
uint16_t val = ...;  xQueueSend...(&val, ...);   // copies 4 bytes from a 2-byte object
```

**Failure mode:** `xQueue...` copies `uxItemSize` = 4 bytes starting at `&val`, i.e. a **2‑byte out‑of‑bounds read of the ISR stack**. You happen to get the right number on little‑endian, so it "works" until the optimizer places `val` at the top of a frame, in a bitfield region, or you compile big‑endian / change the type — then you get garbage samples or a fault (if `val` lands near a guard/MPU region). This is UB regardless.

**Fix:** make both sides agree:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```
(or make the sample type `uint32_t` everywhere). Never rely on the receiver's `sizeof` matching the queue's.

---

## 🔴 5. Task stack of 64 words with `char buf[64]` + `sprintf()` → guaranteed stack overflow

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** 64 words = **256 bytes**. `ProcessTask` alone needs `buf[64]` (64 B) + `v` + saved registers + the `sprintf`/`vsnprintf` frame (newlib‑nano typically 150–400 B, plus `%lu` handling). It will smash the task's own stack into the adjacent TCB/other task's stack → corrupted locals, "impossible" crashes, or `configCHECK_FOR_STACK_OVERFLOW` firing sporadically. Also the return value is ignored, so if creation *fails* (heap too small) you silently run with no worker and an overflowing ISR‑fed queue.

**Fix:**

```c
configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
```
Enable `configCHECK_FOR_STACK_OVERFLOW = 2`, implement `vApplicationStackOverflowHook()`, and validate with `uxTaskGetStackHighWaterMark()`. Also size the heap (`heap_4.c` / `configAPPLICATION_ALLOCATED_HEAP`) for queue + mutex + TCBs + 2 stacks + 256 B of buffers.

---

## 🟠 6. `sampleCount` is shared ISR↔task state with no protection, is not `volatile`, and is updated in the wrong order

```c
xQueueSend(...);      // consumer may wake HERE
sampleCount++;        // ...but the counter is only bumped afterwards
...
sprintf(buf, "... total=%lu", sampleCount);   // in the task
```

**Failure mode:**
* Not `volatile` → the compiler is free to cache the value in a register across the loop (and it's a genuine data race in the C memory model).
* Read‑modify‑write (`LDR/ADD/STR`) in the ISR is non‑atomic; if the task ever writes it too, increments are lost.
* Ordering bug: `ProcessTask` can be woken *before* the increment, so it prints a stale/off‑by‑one total.

**Fix:** remove the ISR from the equation entirely — count in the consumer (single writer, no race, no `volatile` needed for correctness across contexts):

```c
void ProcessTask(void *arg) { uint32_t total = 0; ... total++; ... }
```
If the ISR *must* own it, declare `static volatile uint32_t sampleCount;`, increment **before** the queue send, and read it in the task inside `taskENTER_CRITICAL()/taskEXIT_CRITICAL()` (an aligned 32‑bit load is atomic on CM4, but the critical section gives you a consistent snapshot together with the drop counter).

---

## 🟠 7. Binary semaphore used as a mutual‑exclusion lock → unbounded priority inversion; return values ignored

```c
spiLock = xSemaphoreCreateBinary();
xSemaphoreTake(spiLock, portMAX_DELAY);   /* return value ignored */
```

**Failure mode:**
* A binary semaphore has **no priority inheritance**. If a low‑priority task holds `spiLock` during a long SPI transfer and `ProcessTask` (priority 2) blocks on it, the low‑priority task is stuck behind medium‑priority work → the high‑priority task's latency is unbounded (classic Mars Pathfinder inversion). Worse, it can deadlock logically if the holder is preempted by something that also needs the lock.
* Ignoring `xSemaphoreTake`'s return value means an error path that forgets `xSemaphoreGive` (or a failed take) either deadlocks or lets two writers into `SPI_Write` concurrently → interleaved/garbled SPI frames.
* A binary semaphore also permits "giving" it when nobody took it, silently breaking mutual exclusion.

**Fix:** use a mutex (priority inheritance + no give‑by‑stranger):

```c
spiLock = xSemaphoreCreateMutex();           /* configUSE_MUTEXES = 1 */
/* or xSemaphoreCreateRecursiveMutex() if SPI_Write may be re-entered */
if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) { ...; xSemaphoreGive(spiLock); }
```
Also prefer a **finite timeout** over `portMAX_DELAY` on the lock so a stuck SPI driver can't hang the system forever, and keep the critical section as short as possible.

---

## 🟠 8. ISR never clears the ADC interrupt source (and never handles overrun) → interrupt storm

```c
void ADC_IRQHandler(void) { uint16_t val = ADC1->DR; ... }   /* no flag clear */
```

**Failure mode:** If the peripheral's EOC/OVR flag isn't cleared by the read (true for many ADCs, and on STM32 you must still clear `ADC_SR_EOC`/handle `OVR` when `DMA` isn't used), the NVIC pending bit is re‑asserted immediately: the handler re‑enters forever, the queue fills, samples are lost, and no other interrupt (including SysTick) runs — the system appears to hang. There's also no overrun handling, so the first sample after a slow consumer is silently the wrong one.

**Fix:**

```c
void ADC_IRQHandler(void)
{
    uint16_t val; BaseType_t woken = pdFALSE;
    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;
        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) droppedSamples++;
        ADC1->SR = ~(uint32_t)ADC_SR_EOC;   /* or however your IP requires */
    }
    if (ADC1->SR & ADC_SR_OVR) { ADC1->SR = ~ADC_SR_OVR; overrunCount++; }
    portYIELD_FROM_ISR(woken);
}
```
Also: `NVIC_EnableIRQ()` is called before the ADC is configured, so a stale pending flag can fire the handler on garbage — configure the peripheral, clear pending, *then* enable the IRQ. (Best long‑term fix: ADC→DMA circular buffer, ISR fires only on half/complete, and just does a `FromISR` notify.)

---

## 🟠 9. Queue overflow is silently ignored

**Failure mode:** 16 slots, an ISR producer, and a consumer that blocks on SPI. When the queue is full, `xQueueSendFromISR` returns `errQUEUE_FULL` and the sample is dropped — nobody knows. You get silently decimated data with no diagnostic.

**Fix:** decide a policy and implement it: count drops (and report them), or use overwrite‑oldest semantics (ring buffer / `xQueueOverwrite` for a single‑slot "latest value" queue), or slow the producer / deepen the queue / use DMA.

---

## 🟡 10. Unchecked `NULL` from the kernel object constructors

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
```

**Failure mode:** Both return `NULL` if the heap can't satisfy the request. `NULL` is then passed to `xQueueSend/xSemaphoreTake`; with `configASSERT=1` you get an assert, otherwise a `NULL`‑dereference hard fault at the first sample. Note the queue also allocates its 16×4‑byte storage *and* the static queue/name structures from the same heap as the task stacks.

**Fix:** `configASSERT(spiLock != NULL && adcQueue != NULL);` plus a real error path (blink/reset), or switch to `configSUPPORT_STATIC_ALLOCATION` + `xQueueCreateStatic()`/`xSemaphoreCreateMutexStatic()` so allocation happens at link time.

---

## 🟡 11. `sprintf` instead of `snprintf`, and `%lu` vs `uint32_t` portability

**Failure mode:** `sprintf` is unbounded (fine today, a buffer overflow the day someone lengthens the format string), drags in the full newlib formatter (tens of kB of flash + the stack you already don't have — see bug 5), and `%lu` with a `uint32_t` is only correct because `uint32_t` happens to be `unsigned long` on `arm-none-eabi` — it's not portable (`uint32_t` is `unsigned int` on some toolchains/libraries → varargs mismatch and garbage output). `%u` with a `uint16_t` is an `int`/`unsigned` mismatch (benign here, still not clean).

**Fix:**

```c
int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                 (unsigned)v, (unsigned long)total);
if (n > 0 && n < (int)sizeof buf) SPI_Write(buf, n);
```
Ideally format with integers by hand or use `configPRINT`‑style minimal code.

---

## 🟡 12. `for(;;);` after `vTaskStartScheduler()` is a silent dead end

**Failure mode:** `vTaskStartScheduler()` only returns on failure (insufficient heap for the idle task). Then you spin in an empty infinite loop — no watchdog feed, no LED, no reset — indistinguishable from a hang. (An empty statement loop is also technically "no forward progress" UB.)

**Fix:**

```c
vTaskStartScheduler();
for (;;) { /* scheduler could not start: feed nothing, blink, NVIC_SystemReset() */ }
```

---

# Corrected version

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"

static QueueHandle_t    adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t droppedSamples;   /* ISR writes, task reads */

#define ADC_QUEUE_LEN 16u

void ADC_IRQHandler(void)
{
    uint16_t   val;
    BaseType_t woken = pdFALSE;

    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;                     /* read clears EOC on most IPs */
        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
            droppedSamples++;                         /* overflow policy: count drops */
        }
        ADC1->SR = ~(uint32_t)ADC_SR_EOC;             /* clear for IPs that need it */
    }
    if (ADC1->SR & ADC_SR_OVR) { ADC1->SR = ~ADC_SR_OVR; /* + count */ }

    portYIELD_FROM_ISR(woken);                        /* never forget this */
}

void ProcessTask(void *arg)
{
    uint16_t v;
    uint32_t total = 0;               /* counted here: single writer, no race */
    char     buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            total++;
            if (xSemaphoreTake(spiLock, pdMS_TO_TICKS(100)) == pdTRUE) {
                int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu drop=%lu\r\n",
                                 (unsigned)v, (unsigned long)total,
                                 (unsigned long)droppedSamples);
                if (n > 0 && n < (int)sizeof buf) {
                    SPI_Write(buf, n);
                }
                xSemaphoreGive(spiLock);              /* every successful take */
            }
        }
    }
}

int main(void)
{
    Board_Init();                 /* ADC configured, but IRQ left disabled */

    spiLock  = xSemaphoreCreateMutex();                       /* priority inheritance */
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t)); /* item size == sender type */
    configASSERT(spiLock != NULL && adcQueue != NULL);

    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); /* >= 5 */
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();
    for (;;) { /* scheduler start failed: blink / NVIC_SystemReset() */ }
}
```

Configuration checklist that goes with this code:

```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY  5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY          5     /* raw/shifted per port */
#define configKERNEL_INTERRUPT_PRIORITY               15    /* SysTick & PendSV lowest */
#define configCHECK_FOR_STACK_OVERFLOW                2
#define configUSE_MUTEXES                             1
#define configASSERT(x)                               if(!(x)) taskDISABLE_INTERRUPTS(), for(;;);
/* + implement vApplicationStackOverflowHook(), size the heap for queue+mutex+TCBs+stacks */
```

**Top three to fix first:** the ISR priority (0 → 5) + `xQueueSendFromISR`/`portYIELD_FROM_ISR`, the `sizeof(uint32_t)` vs `uint16_t` queue mismatch, and the 64‑word task stack — those three alone will take the system down in ways that look like random corruption.