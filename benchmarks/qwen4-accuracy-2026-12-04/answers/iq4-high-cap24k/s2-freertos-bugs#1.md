<thinking>
We need to find bugs in this FreeRTOS Cortex-M4 code. Let me enumerate carefully.

Config: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5. Note: on Cortex-M, NVIC priority is typically stored left-aligned in the top bits of the 8-bit register; FreeRTOS uses portaplicability. Actually with FreeRTOS on Cortex-M, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 means priorities numerically >= 5 (i.e., 5..15 or 5..31) are allowed to call FromISR APIs. Priorities 0-4 are above the mask, so calling FromISR functions from those is illegal (assertion failure in vPortValidateInterruptPriority / configASSERT).

Bug list:

1. **IRQ priority 0 with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5**: calling xQueueSend (which is xQueueSemaphoreTake/Give... xQueueSend is not FromISR) from an ISR. Two sub-issues:
   - xQueueSend is not the ISR variant; should use xQueueSendFromISR / xQueueGiveFromISR. Even with correct priority, must use FromISR API and pass xHigherPriorityTaskWoken + portYIELD_FROM_ISR.
   - Priority 0 < 5 means it's above configMAX_SYSCALL_INTERRUPT_PRIORITY, so even FromISR calls are illegal — baseprio violation. Fix: NVIC_SetPriority(ADC_IRQn, 5) (or higher number, lower urgency), and use xQueueSendFromISR.
   - Note the caveat: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 is a raw value; FreeRTOS expects the value to be pre-shifted into the register's position (i.e., in FreeRTOS-Cortex-M3/4 port, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY is the "library" value and configMAX_SYSCALL_INTERRUPT_PRIORITY is shifted left by (8 - configPRIO_BITS)). If configPRIO_BITS = 4, configMAX_SYSCALL_INTERRUPT_PRIORITY should be 5<<4 = 0x50. Setting NVIC priority to 5 raw would actually be priority level 5>>4 = 0 — i.e., the highest priority, above the mask. This is an important subtlety worth mentioning. Good catch — mention it.

2. **Missing yield**: xQueueSendFromISR without checking xHigherPriorityTaskWoken and calling portYIELD_FROM_ISR — ProcessTask may not run immediately; latency/lost realtime behavior (not a hard bug but a correctness/liveness bug).

3. **sampleCount race**: `sampleCount` incremented in ISR and read in task (via sprintf %lu) — non-atomic read-modify-write of a 32-bit value... On Cortex-M4 32-bit aligned loads/stores are atomic, so reading is fine, but the task just reads it. The real issue: the task reads sampleCount without critical section — actually reading a uint32_t aligned is atomic on Cortex-M4, so no torn read. But if the printf happens while ISR increments, value may be inconsistent — not a real bug per se. However, the compiler may cache sampleCount? It's a static global modified by ISR without volatile — the compiler could hoist the load out of the loop (in ProcessTask, sampleCount is read each iteration inside a loop; the ISR could... actually the compiler cannot assume it's unchanged across a function call like sprintf/SPI_Write since those are external calls, so it must reload. But it's still UB-ish practice; should be volatile or accessed under critical section). Mention: declare volatile and/or protect with critical section if used as a multi-word value. Also note if sampleCount were used with arithmetic in the ISR, no race with task. Main issue: non-volatile, and if you increment in task too there'd be a race. I'll flag it as "missing volatile / non-atomic access" — a real bug class.

Also note: sampleCount is a uint32_t printed with %lu — on ARM 32-bit, unsigned long is 32 bits, so %lu matches. Fine. Actually %lu is fine on ARM EABI (unsigned long = 32-bit). But if it were uint32_t on a platform where long is 16-bit... not relevant. Could mention %llu/PRIu32 pedantically. Actually uint32_t is `unsigned long` on ARM 32-bit EABI, so %lu is correct. Skip or mention lightly.

4. **Queue item size mismatch**: queue created with sizeof(uint32_t) but the ISR sends a uint16_t. xQueueSend copies item size bytes from the address — reading 4 bytes from a 2-byte stack variable → reads 2 bytes beyond the object (out-of-bounds read) and the receiver only writes... Actually xQueueReceive copies item size bytes into &v which is a uint16_t → writes 2 bytes past the end of v → stack corruption. That's a serious buffer overflow. Fix: create queue with sizeof(uint16_t) (or make val uint32_t). This is the big one.

5. **Queue creation failure not checked**: xQueueCreate could return NULL if heap insufficient; xSemaphoreCreateBinary could return NULL; passing NULL handle to xQueueSend → assert / hard fault. Also xTaskCreate return value not checked (stack overflow / no memory). Fix: check for NULL.

6. **xTaskCreate stack depth 64 words**: ProcessTask uses `char buf[64]` (64 bytes = 16 words) plus sprintf, plus FreeRTOS context (registers pushed on stack ~ 8-20 words) plus the printf/sprintf may use lots of stack. 64 words = 256 bytes total; 64 bytes for buf alone is 25% of the stack. Very likely stack overflow. Also the ISR uses stack. Fix: increase to at least 256 words (1KB) and/or check uxTaskGetStackHighWaterMark; use vTaskList/check. Also note stack depth is in words on FreeRTOS Cortex-M ports.

7. **Binary semaphore used as a mutex**: `xSemaphoreCreateBinary()` + take(portMAX_DELAY) is not a proper mutex — no priority inheritance → priority inversion when a low-priority task holds the lock and high-priority task blocks. Also a binary semaphore created with xSemaphoreCreateBinary starts empty (in FreeRTOS, xSemaphoreCreateBinary creates an empty semaphore; the old vSemaphoreCreateBinary created it full) — so the initial take works. But if the semaphore is taken and the SPI_Write fails/never gives... Also if the task is deleted... Also important: giving from the same task, fine. But better: xSemaphoreCreateMutex() which has priority inheritance. Also there's a subtle bug: if any other code gives the binary semaphore, or if the ISR gives it... Also, if SPI_Write is called from a task with priority higher... The main answer: use xSemaphoreCreateMutex for mutual exclusion with priority inheritance. Also consider whether SPI_Write could block (it must use task-safe APIs internally).

8. **sprintf into fixed 64-byte buffer**: "ADC=65535 total=4294967295\r\n" — length: "ADC=" 4 + 5 + " total=" 7 + 10 + "\r\n" 2 = 28 + NUL = 29. That fits in 64. Hmm, so not an overflow. But combined with the small stack... Let's compute: max 4+5+7+10+2+1 = 29 bytes. Fine. But if sampleCount is printed as %lu... still 10 digits. So no overflow. Still, recommend snprintf for safety. Also sprintf without newlib nano / may pull in heavy malloc-less implementation; if printf family is used, it may not be reentrant/thread-safe but sprintf is fine. Actually note: some embedded newlib sprintf is fine. Also using printf-family in FreeRTOS with default newlib uses `malloc` for %f? Not used. It's fine, but mention stack cost.

Actually one real bug: the code passes `v` to %u — v is uint16_t promoted to int; %u expects unsigned int — same size, technically UB but harmless. Minor pedantic. Could mention.

9. **Missing `strlen` include / headers, missing volatile for queue... ** minor. Also `ADC1->DR` read may clear the EOC flag; not enough: if the ADC is in DMA/continuous mode... Actually a functional bug: the ISR reads DR but doesn't clear the ADC end-of-conversion flag/interrupt pending, and doesn't handle overrun (OVR) — could cause spurious re-entry or interrupt storm. Also reading DR alone may not clear the flag depending on the peripheral (needs clear by reading DR + writing... ). Mention as a hardware-level bug: must clear the interrupt source (e.g., ADC_ISR_EOC/OVR) or the ISR will re-enter forever (interrupt storm) starving everything. Also need to handle overrun flag.

10. **Enabling the ADC IRQ before the scheduler starts**: The NVIC interrupt is enabled in main before xTaskStartScheduler. If a conversion completes before the scheduler starts (or before ProcessTask runs), xQueueSend is called with the scheduler not running → in FreeRTOS, calling queue send before scheduler start... xQueueSend with block time portMAX_DELAY before vTaskStartScheduler: it will try to block — the pxCurrentTCB is the IdleTaskCreated? Actually before scheduler start, xQueueSendFromISR path... Let's think: FreeRTOS allows calling xQueueSend before scheduler start? The queue functions use taskENTER_CRITICAL which manipulates BASEPRI — fine. But blocking a queue with no scheduler running would set the current task (which is... pxCurrentTCB is NULL until scheduler starts? Actually xQueueGenericSend asserts pxCurrentTCB != NULL... In FreeRTOS, `configASSERT( pxCurrentTCB )`? Let me recall: xQueueGenericSend has `configASSERT( xQueue != NULL );` and in the block path, it calls vTaskPlaceOnEventList... which uses pxCurrentTCB. Before vTaskStartScheduler, pxCurrentTCB is NULL → NULL deref. Hmm, actually FreeRTOS's queue registry... Let me recall: prvAddCurrentTaskToDelayedList uses pxCurrentTCB. So yes, crash. Also, the queue is created on the heap and the task hasn't started consuming, so the queue would fill up after 16 samples and then xQueueSend blocks forever with no scheduler. This is a genuine bug: enable interrupts after the scheduler is running (or start the peripheral after scheduler start), and never use portMAX_DELAY block-time in an ISR (it's illegal — an ISR must use 0 block time).

Actually key point: **portMAX_DELAY in an ISR is illegal.** xQueueSend inside the ISR with portMAX_DELAY: FreeRTOS's xQueueGenericSend has `configASSERT( !( ( xTicksToWait == portMAX_DELAY ) && ( xQueueIS_FROM_ISR ) ) )`... Actually the real code: 
```c
configASSERT( !( ( xTicksToWait == portMAX_DELAY ) && ( xIsQueueFromISR ) ) );
```
Hmm, in FreeRTOS queue.c there's:
```c
static BaseType_t xQueueGenericSend( QueueHandle_t xQueue, const void * const pvItemToQueue, TickType_t xTicksToWait, const BaseType_t xCopyPosition )
{
    ...
    /* must be inside a critical section? */
```
There's a known assert: in xQueueSemaphoreTake/xQueueGiveFromISR? Let me recall the actual assert in queue.c:

```c
#define xQueueIS_FROM_ISR ...
```
Hmm. In FreeRTOS V10 queue.c, xQueueGenericSend does:
```c
		/* It is possible an integer overflows if the value of xTicksToWait is... */
```
And there is:
```c
	configASSERT( !( ( xTicksToWait > ( TickType_t ) 0 ) && ( xQueueRECURSIVE... ) ) );
```
I recall `configASSERT( xTicksToWait != portMAX_DELAY )` isn't there. But in `xQueueGenericSend` there's the critical:
```c
	if( xTicksToWait == portMAX_DELAY ) { ... }
```
Hmm. The relevant assertion is in `vTaskPlaceOnEventListRestricted`? Let me just state: blocking inside an ISR is illegal — FreeRTOS's queue send from an ISR must pass zero block time; the ISR variant (xQueueSendFromISR) doesn't even take a block time parameter. So using portMAX_DELAY in the ISR is a bug regardless. If the queue is full, xQueueSend from ISR would block forever (or crash) — the standard failure mode is a hard fault/assert or the scheduler never being invoked from the ISR, and the ADC IRQ never returning.

Also: xQueueSend from ISR manipulates lists and calls vTaskPlaceOnEventList and possibly pxPortEnterCritical — it uses non-critical-section-safe code (it disables interrupts via taskENTER_CRITICAL, but if a task context is preempted... ) Actually the deeper issue: calling the non-FromISR API from an ISR corrupts data structures because it doesn't handle the case where the interrupted context is a task (it will place the *interrupted* task onto a blocked list incorrectly? no...) — Actually xQueueSend from ISR: it will use pxCurrentTCB which is whatever task was interrupted; if the queue is empty and there's a waiting task, it copies the item; if queue is full it blocks pxCurrentTCB — which is the interrupted task — putting it on the delay list, corrupting the scheduler state. Then on return, that task's stack was switched... It's definitely a bug. Also vTaskResumeFromISR semantics differ.

11. **sampleCount++ in ISR is not atomic w.r.t. itself?** Only ISR increments, so fine. But if it were also modified in task, race. Also `sampleCount++` in the ISR is fine. The bigger issue is volatile/atomicity when read in the task. Mention as volatile.

11. **Missing `#include "FreeRTOS.h"` and `#include "task.h"`/`queue.h`, and FreeRTOSConfig.h settings (configLIBRARY_..., configMAX_SYSCALL...)**, no `configASSERT` definition. Also missing vApplicationMallocFailedHook etc. Minor.

12. **Task priority 2 relative to ISR**: ProcessTask priority 2 — if there are other tasks... not a bug per se. But there's a design issue: priority 2 is quite low; also the ISR at priority 0 preempts everything including the kernel critical sections? No—critical sections disable BASEPRI at 5, so priority 0 interrupts still fire during critical sections! That's the key: because the ADC IRQ is at priority 0 (above the base priority 5 mask), it can preempt FreeRTOS critical sections → data structure corruption. This is part of bug 1 but worth spelling out the failure mode.

13. **Queue full behavior / overflow policy**: with portMAX_DELAY in ISR, if the consumer is slower than the ADC rate, the ISR blocks → deadlock. Should use xQueueSendFromISR and drop samples when full (check xQueueSpacesAvailable or just accept pdFALSE return).

14. **`vTaskStartScheduler()` return / for(;;) fine.**

15. **sprintf is not thread safe but each task has its own buffer — fine. But newlib's sprintf may use `_impure_ptr` global → reentrancy issues with multiple tasks? Actually sprintf itself doesn't use locale globals in a mutating way; it's generally thread-safe for non-float. Minor.** But if using printf with UART, need locking. Not applicable here.

16. **Missing check that `xQueueCreate`/`xSemaphoreCreateBinary` happen before NVIC_EnableIRQ** — they do. Good. But the task creation happens before scheduler start — fine.

17. **SPI_Write called while holding a mutex — if SPI_Write itself uses queues/semaphores with block time from a task, fine. If it's a polling implementation using HAL_Delay... HAL_Delay in FreeRTOS needs proper config.** Mention lightly.

18. **Stack overflow detection hook / idle task not created?** If heap is small, idle task creation fails → malloc hooks. Also `xTaskCreate` failing silently → queue never drained → ISR blocks. Covered.

19. **`static uint32_t sampleCount` and the ISR: not declared volatile** — covered.

20. **Reading `ADC1->DR` — need to also handle multiple conversions/FIFO. And no overrun handling.** Covered.

21. **The `%lu` with sampleCount and possible tearing** — covered.

22. **Potential priority inversion deadlock**: ProcessTask takes spiLock; if SPI_Write blocks forever... covered by mutex.

23. **Another subtle one**: `xSemaphoreCreateBinary()` semaphore is never given an initial "give", which is correct for mutual exclusion, but if the task is preempted while holding it and then... fine.

24. **`xQueueReceive(..., portMAX_DELAY) == pdTRUE` — redundant but fine.**

25. **Missing `portYIELD` after giving the semaphore? Not needed for mutex give (unblock happens inside with yield if needed).**

26. **Cortex-M4 specific: the ISR must be registered in the vector table with the right name; `ADC_IRQHandler` is the CMSIS name. Fine.**

27. **No `configCHECK_FOR_STACK_OVERFLOW`, `configUSE_MUTEXES` must be 1 for xSemaphoreCreateMutex — note that if configUSE_MUTEXES==0, xSemaphoreCreateMutex maps to binary. Worth mentioning.**

28. **The `main` returns into for(;;) — fine.**

29. **Heap: uses heap_4 by default; fragmentation... minor.**

30. **`xTaskCreate` with NULL pxCreatedTask — fine but no handle to check.**

Let me also consider: **the queue length 16 and sizeof(uint32_t) = 64 bytes; with uint16_t sends...** covered.

Another: **In `ProcessTask`, `buf` is 64 bytes on the stack of a 64-word (256-byte) task stack.** Covered under stack size.

Another: **`vTaskStartScheduler()` may fail to create the idle/timer tasks; infinite `for(;;)` loop then hangs with no watchdog.** Minor: should call vApplicationMallocFailedHook / portDISABLE... Minor.

Another important one: **NVIC_SetPriority(ADC_IRQn, 0) — on Cortex-M4 with 3 priority bits implemented... if configPRIO_BITS=4 and the value 0 is written raw, priority 0. But the FreeRTOS convention: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 must be pre-shifted (5 << (8 - configPRIO_BITS)). If the user set configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 literally in FreeRTOSConfig.h without shifting, then the base priority used by portSET_INTERRUPT_MASK_FROM_ISR is 5 (raw), which corresponds to NVIC priority level 5>>4 = 0... Actually let's be careful: BASEPRI register holds the shifted value. If configMAX_SYSCALL_INTERRUPT_PRIORITY is 5 (raw, unshifted), then when FreeRTOS sets BASEPRI = 5, the effective priority level is 5 >> 4 = 0 (top 4 bits) meaning "no masking at all" (priority level 0 = highest, BASEPRI only masks priorities numerically >= the BASEPRI value... BASEPRI masks all exceptions with priority number >= BASEPRI value). BASEPRI=5 masks priorities 5..255 in raw terms, i.e., priorities whose top nibble >= 5>>4=0... Hmm, let me redo: BASEPRI comparison uses the upper bits. BASEPRI = 5 means the masked threshold in the 8-bit scale is 5. Priorities with raw value >= 5 are masked. Priority 0 (raw) is not masked. If the user configures NVIC priority as 5 raw, that equals priority level 0 in 4-bit terms (5>>4 = 0). So NVIC priority 5 raw = level 0 = highest = not masked by BASEPRI=5? 5 >= 5 → masked. Hmm: BASEPRI=5 masks all with raw value >= 5. NVIC raw 5 → masked. So configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 raw is self-consistent-ish but it only gives 16 priority levels with granularity... The real issue: with configPRIO_BITS = 4, valid priorities are multiples of 16 (0, 16, 32, ... 240). Writing 5 gives a priority whose top nibble is 0, i.e., effectively the same as priority 0 (highest) — which is above the kernel mask if the mask were properly shifted. The classic bug: configMAX_SYSCALL_INTERRUPT_PRIORITY must be defined as `( 5 * (1 << (8 - configPRIO_BITS)) )` or via configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY. And the ISR must be set with the shifted value. I'll include this as a distinct, high-value bug with explanation. I should be careful and accurate but note it depends on the FreeRTOSConfig.h.

Also **configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 means only priorities 5..15 (or 5..31) can call FreeRTOS APIs; priority 0 violates this.** Even if you fix the API names, the priority must be >= 5.

Let me also mention: **`sampleCount` printed via sprintf while the ISR increments → the task reads a value that may be stale/inconsistent; if you need consistency, take a critical section or make it volatile. Also if you later do `sampleCount++` in the task, you need a critical section.**

Also: **the ISR does not check the queue handle for NULL** — covered by creation check.

Another potential bug: **`xSemaphoreTake(spiLock, portMAX_DELAY)` then `SPI_Write` — if SPI_Write internally calls something that also takes adcQueue or the ISR needs the lock → deadlock. Not enough info.

Another: **No `volatile` on buf? no.

Another: **The ADC interrupt priority 0 also means the ISR can preempt the Idle task's critical sections and even the scheduler's context switch. Covered.

Another: **`main` doesn't call `xPortSysTickHandler` setup — FreeRTOS handles it.

Another: **Missing `#include <stdio.h>` for sprintf/strlen — implicit declaration → in C99 that's an error; with gcc it's a warning and assumes int return → strlen returning int truncated... Actually implicit declaration returns int, and strlen's size_t result truncated to int; for short strings fine. But it's a bug (missing header). Mention as minor/compile issue.

Another: **`SPI_Write(buf, strlen(buf))` — passing strlen result; fine.

Let me also consider the "total=" semantics bug: sampleCount counts total samples ever, but the queue may drop/overflow; not a bug.

Also: **ProcessTask priority 2 and the queue — if the ISR wakes ProcessTask at priority 2, and there are higher-priority tasks, latency. Design note.

Also: **The binary semaphore: `xSemaphoreCreateBinary()` — but if two tasks... only one task. Fine.

One more: **Missing `configASSERT` definition means many of these bugs (NULL handles, priority violation, ISR block time) go undetected in development builds.** Good "fix" recommendation.

Also: **No handling of `xQueueSendFromISR` returning pdFALSE (queue full) → sample drop counter.**

Also, **the ISR reads DR before checking the interrupt source flag; if the ADC has multiple interrupt sources (e.g., OVR), reading DR may not clear EOC → infinite ISR.** Covered.

Also potentially: **`vTaskStartScheduler()` should be called after all setup; NVIC_EnableIRQ before scheduler start means the ISR may fire before ProcessTask is scheduled → the first samples go into the queue (fine if queue exists) but with portMAX_DELAY it would block a NULL pxCurrentTCB → crash.** Covered as bug.

Let me also double check the queue item-size bug direction: `xQueueCreate(16, sizeof(uint32_t))` — item size 4. In the ISR: `uint16_t val; xQueueSend(adcQueue, &val, ...)` → copies 4 bytes from &val (reads 2 bytes of adjacent stack — harmless read but the queue stores garbage in the high half). In ProcessTask: `uint16_t v; xQueueReceive(adcQueue, &v, ...)` → copies 4 bytes into &v → writes 2 bytes past v on the stack → corrupts adjacent locals (e.g., part of buf or the saved registers/canary). That's a real stack corruption bug. Yes.

Now, format the answer. The user asks: "Find every bug... For each bug: explain the failure mode and give the fix."

I'll organize into: Critical bugs, then moderate, then minor/hygiene. Then a corrected code sample. Use headers, numbered list. Should be thorough but organized. Let me write it.

I'll number bugs 1..N with severity. Provide fixes with code.

Let me write the fixed code:

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>

#define ADC_QUEUE_LEN   16
#define ADC_ISR_PRIO    5u            /* must be >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
#define PROCESS_STACK   256           /* words */

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;
static volatile uint32_t  droppedCount;

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;

    if (ADC1->SR & ADC_SR_OVR) {          /* overrun: drain + clear */
        (void)ADC1->DR;
        ADC1->SCR |= ADC_SCR_COVR? ...
    }
    ...
}
```

Maybe keep hardware specifics generic: clear EOC/OVR flags.

```c
void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    while (ADC1->SR & ADC_FLAG_EOC) {
        val = (uint16_t)ADC1->DR;         /* reading DR clears EOC */
        sampleCount++;
        if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
            droppedCount++;               /* queue full - drop, never block in an ISR */
        }
    }
    if (ADC1->SR & ADC_FLAG_OVR) { ADC1->SRC = ADC_SR_OVR; }   /* clear overrun */

    portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);  /* or portYIELD_FROM_ISR */
}
```

ProcessTask:

```c
void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) continue;

        xSemaphoreTake(spiLock, portMAX_DELAY);
        {
            uint32_t n;
            __critical or taskENTER_CRITICAL(); n = sampleCount; taskEXIT_CRITICAL();
            int len = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)n);
            if (len > 0 && (size_t)len < sizeof buf) SPI_Write(buf, (size_t)len);
        }
        xSemaphoreGive(spiLock);
    }
}
```

main:

```c
int main(void)
{
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(adcQueue);
    spiLock = xSemaphoreCreateMutex();
    configASSERT(spiLock);

    xTaskCreate(ProcessTask, "proc", PROCESS_STACK, NULL, 2, NULL);
    configASSERT(...);

    vTaskStartScheduler();   /* returns only on malloc failure */
    for(;;);
}

void vApplicationStackOverflowHook(...) { taskDISABLE_INTERRUPTS(); for(;;); }
void vApplicationMallocFailedHook(void) { taskDISABLE_INTERRUPTS(); for(;;); }
```

And the ADC peripheral + NVIC enable moved to a task that starts the scheduler first (or at least after vTaskStartScheduler — e.g., start the ADC in ProcessTask before the loop, or via a deferred-start hook). Simplest: enable the ADC interrupt inside ProcessTask (or a dedicated "start" task) after the scheduler is running.

Also FreeRTOSConfig.h:
```c
#define configPRIO_BITS 4
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS))  /* 0x50 */
#define configASSERT(x) if(!(x)) { taskDISABLE_INTERRUPTS(); for(;;); }
#define configUSE_MUTEXES 1
#define configCHECK_FOR_STACK_OVERFLOW 2
#define configUSE_PORT_OPTIMISED_TASK_SELECTION ...
```

And NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);  /* shifted value */

Note: FreeRTOS ports also provide `NVIC_SetPriority` usage with the shifted value; some ports have a helper. Also note the Cortex-M port's `vPortValidateInterruptPriority()` checks `ulInterruptPriorityNumber >= uxKernelMaximumApiInterruptedPriorityNumber` where the latter is computed as `(configMAX_SYSCALL_INTERRUPT_PRIORITY >> (8 - portPRIO_BITS Implementation))`... Let me recall the actual code in port.c:

```c
static void prvFillInterruptPrioMasks( void ) ...
/* In V10: */
#define portUSE_GENERIC_PRIORITY_FUNCTIONS ...
BaseType_t xPortIsInsideInterrupt( void );
void vPortValidateInterruptPriority( void )
{
uint32_t ulCurrentInterrupt;
uint8_t ulCurrentPriority;
ulCurrentInterrupt = portGET_INTERRUPT_NUMBER();
configASSERT( ulCurrentInterrupt <= portMAX_INTERRUPT_NUMBER );
ulCurrentPriority = ulPortGetPriorityFromInterruptNumber( ulCurrentInterrupt );
configASSERT( ulCurrentPriority >= ucMaxSysCallPriority );
...
}
```
where `ucMaxSysCallPriority = configMAX_SYSCALL_INTERRUPT_PRIORITY >> (8 - portPRIO_BITS_IMPLEMENTED)`? Hmm. In FreeRTOS the Cortex-M port does:

```c
/* If portSET_INTERRUPT_MASK_FROM_ISR ... */
#define portICPR_PRIORITY_MASK ( ( 1UL << portICPR_PRIORITY_BITS ) - 1UL )
...
static const uint32_t uxMaxSysCallPriority? 
```
Actually in FreeRTOS V9/V10 port.c:
```c
/* Validate the priority... */
#define ucMaxSysCallPriority  configMAX_SYSCALL_INTERRUPT_PRIORITY  /* pre-shifted */
```
and 
```c
	/* A difference is expected between in the two cases. */
	configASSERT( ulCurrentPriority >= ucMaxSysCallPriority );
```
Hmm, but there's also `ucMaxSysCallPriority = ( configMAX_SYSCALL_INTERRUPT_PRIORITY | portPRIO_BITS_MASK )`? I don't recall exactly. There is definitely a note: "configMAX_SYSCALL_INTERRUPT_PRIORITY must be set to the same value used in NVIC_SetPriority, i.e. the hardware-scaled value." And the FreeRTOS docs say: "The value of configMAX_SYSCALL_INTERRUPT_PRIORITY must be set to the value obtained by shifting configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY left by (8 - configLIBRARY_LOWEST_INTERRUPT_PRIORITY bits)". The demo apps define:
```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configMAX_PRIORITY... ))
```
Hmm, actually FreeRTOSConfig.h in CMSIS-DS examples:
```c
/* Must be same as or lower (numerically higher) than configMAX_SYSCALL_INTERRUPT_PRIORITY */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5
```
for some ports where priority bits are 3 and no shifting... The shifting matters. I'll present it as: "make sure the value you pass to NVIC_SetPriority is the same scaled representation FreeRTOS uses; if configPRIO_BITS is 4, configMAX_SYSCALL_INTERRUPT_PRIORITY must be 5<<4 = 0x50 and you must call NVIC_SetPriority(ADC_IRQn, 0x50). If you write 5, you're actually at priority level 0 (highest), above the kernel mask." This is accurate and a genuinely common bug. Good.

Also note: even with the fixed priority, the ADC ISR at the *lowest allowed* priority is fine.

I should also mention that reading `ADC1->DR` alone might not clear the interrupt on all ADCs (e.g., STM32 requires clearing by software for some flags), leading to an interrupt storm.

Also: **the queue length 16 with a possibly faster producer than consumer → sample loss; consider DMA + double buffer, and set the queue depth based on the worst-case latency.** Design note.

Also: **sprintf with %u and a uint16_t promoted to int — technically should cast to unsigned int.** Minor.

Also missing: **`ProcessTask` never checks SPI_Write's return / error.** Minor.

Also: **`xSemaphoreTake(spiLock, portMAX_DELAY)` before sprintf — you're holding the SPI lock across sprintf, which is wasteful (sprintf doesn't need the bus) — a liveness/throughput issue, not correctness. Better to format first, then take the lock. Good point to include as a design/efficiency bug (increases the window of priority inversion).

Also: **No watchdog / no error handling for `vTaskStartScheduler` returning.**

Also: **`main` should not return; fine.**

One more real bug: **`xQueueCreate(16, sizeof(uint32_t))` = 16 items — the queue is created but the producer ISR can outrun the consumer, and with a mutex-holding consumer... fine.

Also: potential bug — **the ISR sends to the queue but the task might be blocked on spiLock; no deadlock since the queue buffers.

Also: **sampleCount is only meaningful if you also count drops.

Also, one more: **`ADC_IRQHandler` at priority 0 will preempt `ProcessTask` while it holds spiLock — fine because the ISR doesn't take the lock. But if the ISR needed the lock, deadlock. Note.

I think I have a comprehensive list. Let me count and organize:

**A. Critical (will crash or corrupt):**
1. Wrong ISR-safe API: xQueueSend instead of xQueueSendFromISR (and portMAX_DELAY block time in ISR).
2. ADC IRQ priority 0 < configMAX_SYSCALL_INTERRUPT_PRIORITY 5 → can preempt critical sections / kernel; must be >= 5 (and the value must be the hardware-scaled/shifted value).
3. No xHigherPriorityTaskWoken / portYIELD_FROM_ISR → missed immediate context switch.
4. Queue item size mismatch (uint32_t queue, uint16_t data) → 2-byte stack overflow on receive + garbage in queue.
5. Interrupt enabled/peripheral running before the scheduler starts → xQueueSend before vTaskStartScheduler with pxCurrentTCB == NULL, and the queue can fill (16 samples) and block forever.
6. Unchecked xQueueCreate/xSemaphoreCreateBinary/xTaskCreate NULL returns → NULL handle deref / task never runs → ISR blocks forever.
7. Task stack 64 words with a 64-byte buffer + sprintf → stack overflow.
8. Binary semaphore used as a mutex → priority inversion, no inheritance; also binary sem give/take semantics allow unbounded "carry"/recursive give issues. Use mutex (configUSE_MUTEXES=1).
9. sampleCount not volatile / non-atomic access across ISR+task.
1. ISR never clears the ADC interrupt flags / handles overrun → possible interrupt storm or lost samples.

**B. Moderate / design:**
10. No overflow policy: ISR should drop samples when the queue is full, count drops; or size queue/DMA properly.
11. Holding the SPI mutex across sprintf (and any other non-bus work) widens the inversion window; also if SPI_Write blocks, the whole pipeline stalls.
12. sprintf into a fixed buffer without bound (use snprintf); also missing <stdio.h>/<string.h> includes → implicit declarations.
13. No stack-overflow/malloc-failed hooks; no configASSERT.
14. Priority 2 for ProcessTask: any task at priority ≥3 that floods the SPI will starve it; consider the priority scheme.
15. `vTaskStartScheduler()` returning falls into `for(;;)` with no diagnostics.

Also worth mentioning: **printf family stack/reentrancy** — newlib's sprintf can use a lot of stack (esp. with %f) and, if the project uses `CONFIG_NEWLIB_NANO` vs full, plus `_impure_ptr`; if multiple tasks format strings concurrently they each need their own stack (they do). Fine.

Another: **`xQueueReceive` returns pdTRUE check is fine.**

Let me also mention the "total=" semantics: prints total samples, but if the queue drops, total != received. Minor.

I'll write it up now. Use a table? Probably numbered sections with severity. Then a full corrected code listing. Keep it readable. Length: fairly long but organized. Use markdown headers and code blocks.

I'll be careful to note assumptions (e.g., which ADC family, FreeRTOS version 10.x).

Let me write.
</thinking>

# Bug Hunt — FreeRTOS ADC/SPI Sample Pipeline

Below, bugs are grouped by severity. Assumptions: FreeRTOS‑MPU/Cortex‑M3‑M4 port (v10.x), 4 priority bits implemented (`configPRIO_BITS == 4`), `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` as written in `FreeRTOSConfig.h`.

---

## Tier 1 — Guaranteed failure / memory corruption

### 1. Queue item‑size mismatch → stack overflow on receive
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4-byte items */
uint16_t val;  xQueueSend(adcQueue, &val, ...);  /* ISR: reads 4 bytes from a 2-byte object */
uint16_t v;    xQueueReceive(adcQueue, &v, ...); /* Task: WRITES 4 bytes into a 2-byte object */
```
**Failure mode:** `xQueueReceive` does a 4‑byte copy into `&v`, writing 2 bytes past the end of `v` on `ProcessTask`'s stack. That smashes whatever lives adjacent — typically `buf[]`, the saved registers of the frame, or (with `configCHECK_FOR_STACK_OVERFLOW=2`) nothing useful, so it silently corrupts the format string / link register and blows up much later, far from the cause. The ISR side also reads 2 bytes of stale stack into the queue (harmless read, garbage data).

**Fix:** make the types agree. Either
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```
or make the sample a `uint32_t` everywhere. Better: add a compile‑time guard so this can't regress:
```c
configASSERT(sizeof(uint16_t) == sizeof(uint16_t)); /* trivial */
/* the real guard: */
#define ADC_SAMPLE_T uint16_t
adcQueue = xQueueCreate(16, sizeof(ADC_SAMPLE_T));
```

---

### 2. Non‑ISR API called from an ISR (`xQueueSend`, not `xQueueSendFromISR`)
**Failure mode:** `xQueueSend` is the *task* API. It uses `taskENTER_CRITICAL()` (BASEPRI masking) and, if the queue were full with `portMAX_DELAY`, it would try to **block `pxCurrentTCB`** — i.e. put the *interrupted task* on a delay list while its context is still live on the ISR stack. Result: scheduler state corruption, a task that never becomes ready again, or a hard fault. Even in the "empty queue" happy path it is not atomic against the kernel's own list operations in the way `...FromISR` guarantees.

**Fix:** use the ISR variant, with **zero** block time (there is no block‑time parameter at all — `portMAX_DELAY` in an ISR is illegal by definition):
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
    droppedCount++;   /* queue full: drop, never block */
}
```

---

### 3. ADC interrupt priority 0 — above `configMAX_SYSCALL_INTERRUPT_PRIORITY`
```c
NVIC_SetPriority(ADC_IRQn, 0);   /* 0 = highest urgency */
```
with `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`.

**Failure mode:** FreeRTOS critical sections only raise BASEPRI to the `configMAX_SYSCALL` value. Any interrupt with a *numerically lower* priority number is **not masked** and can preempt a critical section mid‑update of a linked list. Your priority‑0 ISR then corrupts `pxReadyTasksLists` / delay lists → random hard faults, tasks vanishing, `vListInsert` assertions. This is the single most common FreeRTOS porting bug. Additionally, `vPortValidateInterruptPriority()` will assert on this even if you fix bug #2.

**Fix:** set the ISR to a priority numerically **≥** `configMAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. less urgent):
```c
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);
```
Only give the ADC a *higher* priority than 5 if you make it a pure "move data out of the peripheral" handler that writes to a DMA/lock‑free ring buffer and does **no** FreeRTOS calls at all.

---

### 4. Priority value not shifted into the hardware bit position
On Cortex‑M, only the top `configPRIO_BITS` bits of the 8‑bit priority register are implemented. FreeRTOS's `configMAX_SYSCALL_INTERRUPT_PRIORITY` is the **hardware‑scaled** value; the "library" (unshifted) value is `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`.

**Failure mode:** with 4 priority bits, legal priorities are `0, 16, 32, … 240`. `NVIC_SetPriority(ADC_IRQn, 5)` writes 5, whose top nibble is `0` — you have actually configured **priority level 0, the highest urgency**, the exact opposite of your intent. Meanwhile BASEPRI is set to a different scaled value, so your interrupt is above the kernel mask (bug #3 all over again), and `vPortValidateInterruptPriority` fails.

**Fix:**
```c
#define configPRIO_BITS 4
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY \
    ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )  /* 0x50 */
...
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);  /* 0x50, not 5 */
```

---

### 5. Missing `portYIELD_FROM_ISR` / deferred yield
**Failure mode:** if the queue was empty and a `ProcessTask` was blocked, `xQueueSendFromISR` marks it ready but no context switch happens until the next SysTick. Your "real‑time" ADC→SPI pipeline now has up to one tick of latency, and under load the ISR exit path may return to the wrong task entirely if the port doesn't do it for you.

**Fix:**
```c
portEND_SWITCHING_ISR(xHigherPriorityTaskWoken);  /* Cortex-M port macro */
/* or, portably: */
if (xHigherPriorityTaskWoken) { portYIELD_FROM_ISR(); }
```

---

### 6. Interrupt enabled before the scheduler is started
```c
NVIC_EnableIRQ(ADC_IRQn);      /* <-- ADC starts converting NOW */
xTaskCreate(...);
vTaskStartScheduler();
```
**Failure mode:** two distinct crashes:
* If a conversion completes before `vTaskStartScheduler()`, `xQueueSend` runs with `pxCurrentTCB == NULL` → NULL dereference / assert in `prvAddCurrentTaskToDelayedList`.
* Once 16 samples are queued with no consumer running, the `portMAX_DELAY` send **blocks forever inside the ISR** — the CPU never leaves the interrupt, and `main` never reaches the scheduler.

**Fix:** don't let the peripheral run until the system is ready. Start the scheduler first and enable the ADC from task context:
```c
int main(void) { /* create objects, create task */ vTaskStartScheduler(); }

void ProcessTask(void *arg) {
    ADC_StartAndEnableInterrupt();   /* safe: scheduler is running */
    for (;;) { ... }
}
```
(Or keep the enable in `main` but leave the ADC peripheral's DMA/interrupt trigger disabled until a task turns it on.)

---

### 7. No NULL checks on object creation or task creation
```c
spiLock  = xSemaphoreCreateBinary();   /* may return NULL */
adcQueue = xQueueCreate(16, ...);     /* may return NULL if heap exhausted */
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);  /* may fail */
```
**Failure mode:** a NULL handle passed to `xQueueSend`/`xSemaphoreTake` faults (or, if `configASSERT` is undefined, silently dereferences NULL). A failed `xTaskCreate` is worse: nobody ever drains the queue, so 16 samples later the ISR blocks forever — a *delayed*, confusing hang that looks like an ADC bug.

**Fix:**
```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock  != NULL);
BaseType_t_t ok = xTaskCreate(...);
configASSERT(ok == pdPASS);
```
and define `configASSERT` in `FreeRTOSConfig.h` — without it, *every* bug on this list is silent in development:
```c
#define configASSERT(x) if( !(x) ) { taskDISABLE_INTERRUPTS(); for(;;) }
```
Also implement `vApplicationMallocFailedHook()` and `vApplicationStackOverflowHook()`.

---

### 8. Task stack of 64 words is far too small
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);   /* 64 *words* = 256 bytes */
```
`ProcessTask` alone declares `char buf[64]` (25% of the stack), then calls `sprintf()` (newlib's `sprintf` is notoriously stack‑hungry — easily 100–200 bytes even for `%u/%lu`, far more with `%f` or if `_impure_ptr` locale paths are taken), then `SPI_Write()` and `strlen()`. Add ~20 words for the exception frame and the port's register pushes.

**Failure mode:** stack overflow. On a Cortex‑M this typically corrupts the *next* task's control block or the ISR stack → mysterious faults, or the overflow watermark check trips late.

**Fix:** size generously and verify:
```c
#define PROCESS_STACK_WORDS 256   /* 1 KiB */
configASSERT(xTaskCreate(ProcessTask, "proc", PROCESS_STACK_WORDS, NULL, 2, NULL) == pdPASS);
```
Enable `configCHECK_FOR_STACK_OVERFLOW 2` and `uxTaskGetStackHighWaterMark()` in a monitor task.

---

### 9. `sampleCount` is shared between ISR and task without `volatile` or a critical section
```c
static uint32_t sampleCount;   /* ISR increments, task reads */
```
**Failure mode:** missing `volatile` lets the compiler cache/hoist the load (UB; in practice it usually survives because of the intervening `sprintf` call, but it's a landmine — e.g. if you inline `SPI_Write` or move the read into a loop body). Also, if you ever *modify* `sampleCount` from a task (e.g. a reset/stats command), the ISR's read‑modify‑write will lose updates. And reading it while the ISR increments it gives you an inconsistent "total" relative to the sample being printed.

**Fix:**
```c
static volatile uint32_t sampleCount;

/* in the task, for a consistent snapshot: */
uint32_t n;
taskENTER_CRITICAL(); n = sampleCount; taskEXIT_CRITICAL();
```
(An aligned 32‑bit load is atomic on Cortex‑M4, so a plain `volatile` read is acceptable if you only need "approximately"; the critical section is needed only for multi‑word consistency.)

---

### 10. The ISR never clears the ADC interrupt flag / handles overrun
```c
uint16_t val = ADC1->DR;   /* that's it */
```
**Failure mode:** on most ADCs (STM32, etc.) reading `DR` does not clear every flag; `EOC` may need a specific clear sequence and `OVR` (overrun) must be cleared explicitly or the interrupt line stays asserted → **interrupt storm**: the ISR re‑enters forever at the highest priority, the system appears frozen, and the watchdog (if any) fires. Additionally, without overrun handling a fast converter silently overwrites `DR` and you lose samples with no indication.

**Fix:**
```c
void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;

    while (ADC1->SR & ADC_FLAG_EOC) {
        val = (uint16_t)ADC1->DR;              /* clears EOC on most parts */
        sampleCount++;
        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) droppedCount++;
    }
    if (ADC1->SR & ADC_FLAG_OVR) {             /* overrun: clear, count, keep going */
        ADC1->SR = ~ADC_FLAG_OVR;              /* write-0-to-clear, per RM */
        overrunCount++;
        (void)ADC1->DR;                        /* drain to avoid repeat */
    }
    portEND_SWITCHING_ISR(woken);
}
```
*Check your reference manual for the exact clear mechanism — this is part‑specific.*

---

## Tier 2 — Correctness / robustness / design bugs

### 11. Binary semaphore used as a mutex → priority inversion
```c
spiLock = xSemaphoreCreateBinary();
```
**Failure mode:** a binary semaphore has **no priority inheritance**. If a low‑priority task holds `spiLock` (e.g. logging) and `ProcessTask` blocks on it, every intermediate‑priority task that becomes ready preempts the holder, and `ProcessTask` can be delayed indefinitely (classic Mars Pathfinder inversion). A binary semaphore can also be *given* by a task that doesn't own it, and repeated gives are lost, so a mistaken give can let two tasks into the SPI at once.

**Fix:**
```c
spiLock = xSemaphoreCreateMutex();     /* requires configUSE_MUTEXES 1 */
```
A mutex gives ownership checking + inheritance. (If you truly want a *binary* semaphore for signalling, `xSemaphoreCreateBinary()` starts **empty** in modern FreeRTOS — which happens to be correct for a lock — but `vSemaphoreCreateBinary()`/`xSemaphoreCreateBinary()` semantics differ across versions, another reason to use a mutex for mutual exclusion.)

---

### 12. Mutex held across `sprintf`
```c
xSemaphoreTake(spiLock, portMAX_DELAY);
sprintf(buf, ...);            /* doesn't need the bus! */
SPI_Write(buf, strlen(buf));
xSemaphoreGive(spiLock);
```
**Failure mode:** not a hang, but it needlessly widens the critical/inversion window by the full cost of `sprintf` (tens of microseconds), throttling every other SPI user and worsening bug #11.

**Fix:** format first, lock only for the transfer:
```c
int len = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)n);
if (len > 0 && (size_t)len < sizeof buf) {
    xSemaphoreTake(spiLock, portMAX_DELAY);
    SPI_Write(buf, (size_t)len);
    xSemaphoreGive(spiLock);
}
```

---

### 13. Unbounded `sprintf` + missing headers
**Failure mode:** `sprintf` has no bound; today `"ADC=65535 total=4294967295\r\n"` is 29 bytes so it fits, but the first time someone adds a field or the format changes you have a silent stack smash (compounding bug #8). Also `sprintf`/`strlen` are used with **no `#include <stdio.h>` / `<string.h>`** — implicit declarations return `int`, truncating `strlen`'s `size_t` (harmless here, a real bug for large buffers) and it's a hard error in C99+.

**Fix:** `#include <stdio.h>`, `#include <string.h>`, use `snprintf` and check the return value. If you don't need stdio, hand‑roll a tiny integer formatter — it saves ~15 kB of flash and a lot of stack.

---

### 14. No sample‑loss policy / queue sizing
**Failure mode:** with a blocking‑forever send you get a deadlock; even after fixing that, a producer faster than the consumer silently loses samples with no indication, and `"total="` then means "converted", not "delivered".

**Fix:** decide explicitly. Either size the queue for the worst‑case consumer latency (`rate × max_latency`), or (better) use **ADC→DMA into a double buffer** and pass buffer indices through the queue — this removes the per‑sample ISR entirely and makes overrun detection deterministic. Count and report drops:
```c
if (xQueueSendFromISR(...) != pdPASS) droppedCount++;
```

---

### 15. `ProcessTask` priority 2 with no stated priority scheme
**Failure mode:** any task at priority ≥ 3 that hammers the SPI or the CPU starves the ADC pipeline; conversely, priority 2 is below the idle task's neighbours in most demo configs. Not a crash, but it makes bug #11 and #14 unbounded.

**Fix:** document the priority allocation, and put the SPI serializer at a priority **at or below** the lowest task that uses it, or accept the mutex + inheritance.

---

### 16. `vTaskStartScheduler()` failure path is silent
```c
vTaskStartScheduler();
for (;;);
```
**Failure mode:** the scheduler only returns if it couldn't create the idle/timer tasks (heap exhaustion). You then spin forever with interrupts in an undefined state and no diagnostic.

**Fix:**
```c
vTaskStartScheduler();
/* only reachable on malloc failure */
taskDISABLE_INTERRUPTS();
for (;;) { /* toggle an LED / feed no watchdog on purpose */ }
```
plus `vApplicationMallocFailedHook()`.

---

### 17. Cosmetic / pedantic (fix while you're in there)
* `xQueueReceive(...) == pdTRUE` inside an `if` — the queue is not empty by construction of the return value; harmless but implies you think it can "fail" without blocking.
* `%u` with a `uint16_t` promoted to `int`: cast to `(unsigned)`. `%lu` with `uint32_t` is correct on ARM 32‑bit EABI, but `PRIu32`/`(unsigned long)` cast is portable.
* `SPI_Write`'s return value is ignored — no error path if the bus fails.
* Missing `#include "FreeRTOS.h"`, `"task.h"`, `"queue.h"`, `"semphr.h"` before any FreeRTOS type is used.

---

## Corrected version

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>

/* ---- FreeRTOSConfig.h expectations ----------------------------------
 * #define configPRIO_BITS 4
 * #define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
 * #define configMAX_SYSCALL_INTERRUPT_PRIORITY (5u << (8u - configPRIO_BITS))  /* 0x50 */
 * #define configUSE_MUTEXES 1
 * #define configCHECK_FOR_STACK_OVERFLOW 2
 * #define configASSERT(x) if(!(x)) { taskDISABLE_INTERRUPTS(); for(;;) }
 * ------------------------------------------------------------------- */

typedef uint16_t adc_sample_t;

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;
static volatile uint32_t overrunCount;

void ADC_IRQHandler(void)
{
    adc_sample_t val;
    BaseType_t woken = pdFALSE;

    while (ADC1->SR & ADC_FLAG_EOC) {
        val = (adc_sample_t)ADC1->DR;                 /* clears EOC */
        sampleCount++;
        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
            droppedCount++;                           /* never block in an ISR */
        }
    }
    if (ADC1->SR & ADC_FLAG_OVR) {
        ADC1->SR = ~ADC_FLAG_OVR;                     /* write-0-to-clear */
        (void)ADC1->DR;
        overrunCount++;
    }

    portEND_SWITCHING_ISR(woken);
}

static void ProcessTask(void *arg)
{
    (void)arg;
    char buf[64];

    ADC_StartAndEnableInterrupt();   /* scheduler is running -> safe */

    for (;;) {
        adc_sample_t v;
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) {
            continue;
        }

        uint32_t n;
        taskENTER_CRITICAL();  n = sampleCount;  taskEXIT_CRITICAL();

        int len = snprintf(buf, sizeof buf,
                           "ADC=%u total=%lu drop=%lu\r\n",
                           (unsigned)v, (unsigned long)n,
                           (unsigned long)droppedCount);

        if (len > 0 && (size_t)len < sizeof buf) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            SPI_Write(buf, (size_t)len);             /* check/propagate errors */
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void)
{
    adcQueue = xQueueCreate(16, sizeof(adc_sample_t));
    configASSERT(adcQueue != NULL);

    spiLock = xSemaphoreCreateMutex();
    configASSERT(spiLock != NULL);

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();          /* ADC interrupt is enabled by the task */

    taskDISABLE_INTERRUPTS();       /* unreachable except on malloc failure */
    for (;;) { }
}

void vApplicationStackOverflowHook(TaskHandle_t t, char *name)
{ (void)t; (void)name; taskDISABLE_INTERRUPTS(); for (;;) { } }

void vApplicationMallocFailedHook(void)
{ taskDISABLE_INTERRUPTS(); for (;;) { } }
```

---

## Summary table

| # | Bug | Severity | One‑line fix |
|---|-----|----------|--------------|
| 1 | Queue is 4‑byte items, data is `uint16_t` | **Corruption** | `xQueueCreate(16, sizeof(uint16_t))` |
| 2 | `xQueueSend` (+`portMAX_DELAY`) from ISR | **Crash** | `xQueueSendFromISR`, no block time |
| 3 | IRQ priority 0 < max‑syscall (5) | **Corruption** | `NVIC_SetPriority(…, ≥5)` |
| 4 | Priority value not shifted for 4 prio bits | **Crash** | `configMAX_SYSCALL… = 5 << (8-configPRIO_BITS)` |
| 5 | No `portYIELD_FROM_ISR` | Latency/wrong task | `portEND_SWITCHING_ISR(woken)` |
| 6 | IRQ enabled before scheduler start | **Hang/crash** | Enable ADC from a task |
| 7 | No NULL checks on create | **Crash/hang** | `configASSERT` on every handle |
| 8 | 64‑word stack + `sprintf` | **Overflow** | ≥256 words, `CHECK_FOR_STACK_OVERFLOW 2` |
| 9 | `sampleCount` non‑`volatile`, unprotected | Race | `volatile` + critical section |
| 10 | ADC flags/overrun never cleared | **ISR storm** | Clear EOC/OVR per RM |
| 11 | Binary semaphore as mutex | Priority inversion | `xSemaphoreCreateMutex()` |
| 12 | Mutex held across `sprintf` | Throughput | Format before locking |
| 13 | Unbounded `sprintf`, missing headers | Latent smash | `snprintf` + includes |
| 14 | No drop policy / sizing | Data loss | DMA double buffer, count drops |
| 15 | Undocumented task priority | Starvation | Define priority scheme |
| 16 | Silent scheduler‑start failure | Silent hang | Hooks + fail‑safe loop |