<thinking>
We need to find bugs. Let's go carefully.

Config: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5. On Cortex-M, priorities lower number = higher urgency. Interrupts with priority number >= 5 (numerically) can call FreeRTOS API (i.e., lower urgency than or equal to 5... actually priority numerically greater than or equal to 5 means lower urgency, safe). ADC IRQ set to priority 0 = highest urgency, numerically less than 5 → cannot safely call FromISR APIs. Also FreeRTOS on Cortex-M4 uses BASEPRI to mask interrupts with priority >= configMAX_SYSCALL_INTERRUPT_PRIORITY; priority 0 is above the mask so it can preempt a critical section → race on queue data structures → corruption.

Bugs list:

1. NVIC_SetPriority(ADC_IRQn, 0) — too high priority to call xQueueSend. Fix: set to 5 or higher number (e.g., 5, or lower urgency like 5..15). Also ensure configASSERT / xQueueSendFromISR used.

2. Calling xQueueSend (blocking version) from an ISR. Must use xQueueSendFromISR and clear/leave yield. Blocking version from ISR → will assert/corrupt, and portMAX_DELAY in ISR context undefined. Fix: xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) and portYIELD_FROM_ISR().

3. Queue item size mismatch: xQueueCreate(16, sizeof(uint32_t)) but sending uint16_t (&val where val is uint16_t) — queue copies 4 bytes from a 2-byte object → reads 2 bytes of adjacent stack (garbage) — actually reading beyond object; in ProcessTask receive into uint16_t v copies 4 bytes into a 2-byte variable → stack buffer overflow (writes 2 bytes beyond v). Fix: create queue with sizeof(uint16_t) or make val uint32_t.

4. sampleCount is a non-volatile uint32_t shared between ISR and task, modified in ISR and read in task without critical section → torn/racy reads, compiler may cache; also non-atomic increment read-modify-write in ISR vs... ISR is atomic wrt itself, but reading from task while ISR increments → may read stale; and compiler optimization could hoist. Fix: make volatile, guard reads with taskENTER_CRITICAL / critical section, or use a snapshot. Actually increment inside ISR only so read-modify-write is fine; but reading from task can be interrupted—but uint32_t aligned read is atomic on Cortex-M. The bigger problem: no volatile → compiler may cache; and printf may be optimized. Also ordering: sampleCount++ after send means consumer may see count not including current sample. Minor. Fix: volatile + critical section read; increment before sending.

5. ProcessTask stack size 64 words = 256 bytes: buf[64] + sprintf with printf-family (newlib pulls in ~ hundreds of bytes to >1KB) → stack overflow. Also vTaskStartScheduler needs configMINIMAL_STACK_SIZE... Fix: increase stack (e.g., 512+ words) and/or avoid sprintf; check stack high water mark. Also 64 might be below configMINIMAL_STACK_SIZE, and if configCHECK_FOR_STACK_OVERFLOW works, it'd trip.

6. sprintf is not thread-safe and not ISR-safe? It's called in task under the SPI lock but uses locale/heap (newlib _sprintf_r may malloc). Also sprintf lacks bounds → potential buffer overflow if sampleCount large? "ADC=65535 total=4294967295\r\n" = 4 +5 +7+10+2 ≈ 30 chars, fine within 64. But still recommend snprintf. Also the SPI lock is taken but the lock doesn't protect... Actually the semaphore only protects SPI access from ProcessTask; if other tasks use SPI they must take it too. Also the ISR doesn't use SPI so fine. Main bug: mutex vs binary semaphore — using a binary semaphore for mutual exclusion can cause unbounded priority inversion and no inheritance; should use a mutex with priority inheritance (xSemaphoreCreateMutex). Fix.

7. Missing NULL checks after xSemaphoreCreateBinary/xQueueCreate — heap may be insufficient (configSUPPORT_DYNAMIC_ALLOCATION, heap size). Also xTaskCreate return unchecked. If queue creation fails, ISR sends to NULL handle → hard fault.

8. NVIC_EnableIRQ(ADC_IRQn) before scheduler start — actually the ADC IRQ enabled before queue created? Queue is created first (adcQueue assigned before). Order: spiLock, adcQueue, NVIC_SetPriority, NVIC_EnableIRQ. OK queue exists. But the interrupt could fire immediately and call xQueueSend from ISR while scheduler not started — queue exists so it might work but xQueueSend with portMAX_DELAY before scheduler start is bad. Also enabling interrupts before scheduler start is risky; better enable after scheduler start or keep disabled. Also, priority set before enabling — fine. Actually a subtle bug: enabling the IRQ in main before the scheduler runs; if ADC already has data, ISR fires with scheduler off. Should be OK-ish but flag it. Also the ADC interrupt handler doesn't clear the interrupt flag / EOI → infinite interrupt storm if it's a level/flag-based peripheral; must clear ADC status (e.g., ADC1->SR / EOI_CLEARS) — the handler doesn't clear the source flag, so the ISR will re-enter forever → livelock. That's a real bug: no clear of interrupt pending flag / no EOI write. Also no check of which interrupt source.

9. SPI_Write called from a task with no blocking/timeout; if SPI blocks... minor. Also the semaphore is taken but if SPI_Write itself... fine.

10. Missing default/interrupt priority grouping? NVIC_SetPriority on Cortex-M4 with FreeRTOS requires priority bits implementation — configLIBRARY_MAX_SYSCALL... Not necessary.

11. ProcessTask priority 2 while other tasks unknown; if the ISR wakes it and yield not requested (FromISR without yield) latency. Covered by bug 2/fix.

12. `xQueueReceive(...) == pdTRUE` fine.

13. Unused `arg`. Fine.

14. In main, `for(;;);` after vTaskStartScheduler — fine, but should call vApplicationStackOverflowHook etc. Fine.

15. The ADC ISR reads ADC1->DR before checking whether data is ready → could read stale. Minor.

16. Potential bug: no `configASSERT` defined for assert_failed → FreeRTOS configASSERT in queue could hang.

17. sampleCount printed inside lock but read outside critical section — race with ISR update. Also non-atomic read/write could yield torn value if ISR fires mid... on Cortex-M aligned 32-bit access is atomic, so mainly the volatile issue. Still mention.

18. Also, sprintf into buf declared in task but ProcessTask might be preempted? It's local, fine.

19. Missing `portENTER_CRITICAL` around sampleCount increment — but ISR only, fine.

20. Also the queue overflow behavior: if the consumer is slower, xQueueSendFromISR drops (returns errQueueFull) — should handle, and sampleCount increments anyway. Minor design.

Let me also consider: `xQueueSend(adcQueue, &val, portMAX_DELAY)` — in FreeRTOS, xQueueSend from ISR triggers configASSERT(xPortIsInterruptSafe?) Actually vQueueAddToRegistry... The blocking version calls xQueueGenericSend which, in ISR context, would use xTaskGetSchedulerState and may block the scheduler. Some ports assert. Mention.

Also note: priority 0 interrupt is masked-out by BASEPRI during critical sections; FreeRTOS requires that all ISRs that use FreeRTOS API be at priority >= configMAX_SYSCALL_INTERRUPT_PRIORITY (numerically). Priority 0 (and anything 0-4) breaks that.

Also: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 means valid priorities for API use are 5..15 (or up to the number of implemented priority bits, e.g., 5..63 for 6 bits... Cortex-M4 typically 4 priority bits implemented → 0..15; FreeRTOS scales configMAX... to configLIBRARY). Note if only 4 bits implemented, 15 is lowest urgency. So set ADC to e.g. 5 (or higher number).

Also `NVIC_SetPriority(ADC_IRQn, 0)` — also should ensure the value is left-shifted properly; NVIC_SetPriority handles scaling.

Another: the ISR must also handle the queue full and the possibility adcQueue == NULL.

Let me also mention: SPI_Write inside the SPI lock, but ProcessTask blocks on queue and holds the lock only during SPI write — fine. However if SPI_Write is a blocking busy-wait, holding a semaphore with priority 2 task while higher priority tasks... covered by mutex priority inheritance.

Also: buf[64] on a 64-word stack with sprintf → definitely overflow. And sprintf in newlib may use ~ 500 bytes of stack (vfprintf) plus locale locking. Use a smaller formatting or increase stack to at least 512 words / 1-2 KB.

Also, missing `#include`s — not a bug per se.

Another potential: `xTaskCreate(ProcessTask, "proc", 64, ...)` stack depth in words: configMINIMAL_STACK_SIZE typically 128; 64 words = 256 bytes, below minimal. FreeRTOS may warn via configASSERT? There's no assert on stack size in xTaskCreate except... Actually xTaskCreate doesn't assert minimum stack size. But prvInitialiseTaskLists... no. Mention.

Also, the ISR should use `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to ensure prompt processing — with priority 2 task and ISR at higher priority, without yield the task won't run until next tick.

Also potential bug: `sampleCount` shared but ProcessTask prints it — could also just use uxQueueMessagesWaiting.

Let me also consider: reading `ADC1->DR` — for STM32 ADC, need to clear the EOC/SER flag, else repeated interrupts. Yes.

Also missing volatile on adcQueue/spiLock? They're set before scheduler start and never changed → fine.

One more: the binary semaphore is created but the ISR doesn't touch it. If some other ISR used it, must use GiveFromISR.

Also: `main` should be `int main(void)` calling FreeRTOS task-based main or the scheduler start — fine.

Also, `for(;;);` without WFI — minor.

I'll also mention potential issue: heap_1 vs heap_4 with xTaskCreate — fine.

Let me organize the answer into: Critical bugs (1..N) with failure mode + fix, then minor/robustness issues, then corrected code.

Let me write the corrected code.

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"

#define ADC_QUEUE_LEN      16
#define ADC_ISR_PRIORITY   configMAX_SYSCALL_INTERRUPT_PRIORITY /* 5 = safe */
#define PROC_STACK_WORDS   512

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;
static uint32_t           droppedCount;

void ADC_IRQHandler(void)
{
    uint32_t sr = ADC1->SR;
    if (sr & ADC_SR_EOC) {
        uint16_t val = (uint16_t)ADC1->DR;
        BaseType_t xHigherPriorityTaskWoken = pdFALSE;

        sampleCount++;                     /* before posting, so consumer sees it */

        if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
            droppedCount++;                /* queue full - consumer too slow */
        }
        ADC1->SR = ~ADC_SR_EOC;            /* clear source or you get an IRQ storm */
    }
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];

    configASSERT(adcQueue != NULL);
    configASSERT(spiLock != NULL);

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            taskENTER_CRITICAL();          /* short: 32-bit snapshot */
            total = sampleCount;
            taskEXIT_CRITICAL();

            int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
            if (n < 0) n = 0;
            if (n > (int)sizeof buf) n = sizeof buf;

            xSemaphoreTake(spiLock, portMAX_DELAY);
            SPI_Write(buf, n);
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void)
{
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(adcQueue);
    spiLock = xSemaphoreCreateMutex();    /* priority inheritance */
    configASSERT(spiLock);

    /* Leave the IRQ disabled until the objects exist AND priority is safe */
    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIORITY);
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_EnableIRQ(ADC_IRQn);

    if (xTaskCreate(ProcessTask, "proc", PROC_STACK_WORDS, NULL, 2, NULL) != pdPASS) {
        for (;;) { }
    }
    vTaskStartScheduler();
    for (;;) { }   /* only reached if heap exhausted */
}
```

Note: enabling IRQ before scheduler start with FromISR version is OK-ish but xQueueSendFromISR before scheduler start: queue exists, it will copy and set event lists; xTaskPriorityDisinherit etc. Actually calling FromISR APIs before scheduler start is generally not allowed for things that touch task lists — xQueueSendFromISR will call xTaskPriorityDisinherit? It calls pxHigherPriorityTaskWoken logic using vTaskPriorityDisinheritIfRequired... In FreeRTOS, xQueueGenericSendFromISR calls xTaskMissedYield? Let's recall: it does `if( pxQueue->uxMessagesWaiting == 0 )` ... then `if( pxQueue->xTasksWaitingToReceive... )` vTaskPlaceOnEventListRestricted... Then `pxQueue->u.xQueue.... ` and at end `if( (xTasksWaitingForTransmission...)`. There is a call to `xTaskRemoveFromEventList` and then `if( !xListIsEmpty( &(pxTCB->xEventListItem)) )`... then `vTaskMissedYield`? Hmm. Actually FreeRTOS's queue FromISR does call `xTaskPriorityDisinheritIfRequired`? No, that's in mutex give. In xQueueGenericSendFromISR, there's:

```c
if( pxQueue->xTasksWaitingToReceive... )
{
    ...
    if( xTaskRemoveFromEventList( &(pxQueue->xTasksWaitingToReceive) ) != pdFALSE )
    {
        if pxQueue->uxQueueType == queueQUEUE_IS_MUTEX ... 
        else { vTaskMissedYield? }
    }
}
```

Actually there's:
```c
if( xTaskRemoveFromEventList( &( pxQueue->xTasksWaitingToReceive ) ) != pdFALSE )
{
    #if( configUSE_MUTEXES == 1 ) ...
    #else
    ...
    #endif
    if( xTaskGetSchedulerState() == taskSCHEDULER_RUNNING ) { ... }
}
```
Hmm, I recall the code sets `*pxHigherPriorityTaskWoken` and also `vTaskMissedYield`? Let me not go into detail. Best practice: don't fire the ISR before scheduler starts; but since ProcessTask blocks on empty queue, no task is waiting, so the send just copies. Still, safest is to clear pending and enable after vTaskStartScheduler (via a init task) or ensure ADC isn't triggered yet. I'll mention as a robustness note: enable the interrupt from an initialization task after the scheduler starts, or at least clear pending and make sure no conversion is in flight.

Also, note about the priority value scaling: configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 is in "FreeRTOS/kernel units" — with NVIC_SetPriority you pass the library units and it gets shifted. Actually configMAX_SYSCALL_INTERRUPT_PRIORITY is defined as the scaled value (e.g., ( 5 << (8 - configPRIO_BITS) )) in older versions; in newer FreeRTOS (10.x) configMAX_SYSCALL_INTERRUPT_PRIORITY is defined in kernel units already scaled: `#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( 5U | ( configMAX_PRIORITIES - 1 ) )`? Let me recall: In FreeRTOS V10, in FreeRTOSConfig.h:

```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~configPRIO_BITS_MASK ))
```
Hmm. Actually in FreeRTOSConfig.h template:
```c
#define configLIBRARY_LOWEST_INTERRUPT_PRIORITY 15
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
...
#define configMAX_PRIORITIES ( ( unsigned portBASE_TYPE ) configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY )
```
Hmm, not exactly. In the CM4/CM3 port headers:
```c
    #define configMAX_SYSCALL_INTERRUPT_PRIORITY      ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( portPRIO_BITS ...
```
Let me just say: in the Cortex-M port, `configMAX_SYSCALL_INTERRUPT_PRIORITY` is the scaled (hardware) value, and `NVIC_SetPriority` takes library units, so `NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY)` would be wrong if configMAX_SYSCALL is already scaled. The safe idiom: `NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY)` if defined, else ensure the number used is >= 5 and shift accordingly. Also `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` as given in the prompt suggests unscaled library units; then the ISR priority must be >= 5. I'll note this nuance: use configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY with NVIC_SetPriority and assert it.

Also mention: on Cortex-M4 with 4 implemented priority bits, priorities 0..15; FreeRTOS masks with BASEPRI so any interrupt with priority number < 5 (higher urgency) is not masked → it can preempt critical sections. Priority 0 is the worst.

Also note: another subtle bug: the code never calls `portEND_SWITCHING_ISR`/yield; combined with the ISR having the highest priority, the ADC task runs only at the next tick → latency up to 1 tick, and queue overflow.

Also mention the `char buf[64]` with sprintf: the format `%lu` for uint32_t is fine on 32-bit ARM (unsigned long is 32-bit). Fine.

Also: SPI_Write called with the length not NUL-terminated? sprintf NUL-terminates. Fine but with snprintf and truncation it is still NUL-terminated.

Also: potential bug — the queue length 16 with sizeof mismatch means 16*4 = 64 bytes allocated; if changed to uint16 it's fine.

Also mention: no vApplicationMallocFailedHook / stack overflow hook defined.

Also: ProcessTask's priority 2 relative to idle (0) fine.

One more: `sampleCount` also should be reset/init to 0 (static → 0). Fine.

Another: the ISR increments sampleCount even if the queue send fails — mismatch between "total" and actual samples received. Mention.

Also: potential priority inversion: ProcessTask holds spiLock while doing a slow SPI transfer; if a higher-priority task blocks on it, no inheritance (binary semaphore). Use mutex.

Also: `xSemaphoreCreateBinary` used as a lock — if two tasks take it, only one gets it initially; that's fine for mutual exclusion, but with binary semaphores there's the "give from ISR" concern and no inheritance. Also unbounded inversion.

I think I should also mention: if any *other* code (e.g., an ISR) gives spiLock, must use FromISR variants. Not in this snippet.

Also mention: missing `static` linkage is fine.

Also: `ADC_IRQHandler` name must match startup vector — assume yes.

Let me also double-check bug: "queue item size mismatch" — the ISR passes &val where val is uint16_t; the queue memcpy's sizeof(item)=4 bytes from &val → reads 2 bytes past → undefined read. Then receive memcpy's 4 bytes into &v (uint16_t) → writes 2 bytes past v on the task stack → corrupts adjacent locals/saved registers (in ProcessTask, `buf` is adjacent or the frame). That's a stack corruption bug. Good catch — high severity.

Also note the value semantics: even if you fix sizes, you must not assume the extra bytes.

Now, also consider whether FreeRTOS's xQueueSend from an ISR would immediately hard fault: xQueueGenericSend calls `vTaskSuspendAll()` and if the queue is full it calls xTaskPlaceOnEventList → portSLEEP... Actually with the scheduler not started? It's started. It would block the "current task" which is whatever was interrupted → corrupts that task's state, and if xSchedulerRunning it calls `vTaskSwitchContext` via portYIELD? Actually blocking inside ISR → the interrupted task gets suspended, and when it resumes, it returns from a "blocked" state weirdly → likely crash or lost task. Definitely a bug.

Let's write the answer with a table/summary and then details, then fixed code, then a checklist.

I'll also add: the interrupt must not be at priority 0 also because FreeRTOS's critical section (taskENTER_CRITICAL) masks only >= 5; so ISR can corrupt queue linked lists while the queue is being manipulated.

Also add note about `configASSERT` and `vApplicationStackOverflowHook`.

Also: `main` never checks xTaskCreate result; if heap exhausted, ProcessTask never runs but scheduler starts → idle only.

I'll also note the `for(;;);` should include `__WFI()` or taskDISABLE_INTERRUPTS.

Order by severity. Let me write.

Numbering:

**Critical**
1. Blocking API from ISR (xQueueSend + portMAX_DELAY).
2. Wrong ISR priority (0 < 5) — violates BASEPRI masking rule.
3. Queue item size mismatch (uint32_t queue, uint16_t payload) → stack corruption.
4. Interrupt source flag never cleared → interrupt storm/livelock.
5. No portYIELD_FROM_ISR (with #1/#2 fixed) → up to a tick of latency.
6. Task stack 64 words with sprintf → stack overflow.

**Correctness/race**
7. sampleCount not volatile, no critical section, incremented after posting.
8. sprintf instead of snprintf (unbounded), not reentrant/newlib malloc.
9. Binary semaphore as a mutex → priority inversion; use xSemaphoreCreateMutex.

**Robustness**
10. No NULL checks / no configASSERT / no malloc-failed hook.
11. xTaskCreate result unchecked.
12. IRQ enabled before scheduler start (and before queue exists in the general sense — here it's after, but the ordering is fragile); should enable from an init task / clear pending.
13. Queue overflow not handled (dropped samples silently counted).
14. Reading ADC1->DR without checking status/flag; no check of interrupt source.
15. `for(;;);` busy loop (minor).
16. No stack-overflow hook / high water mark check.

Provide fixed code. Provide the "rules" summary.

Also mention NVIC priority grouping: FreeRTOS requires all preemptive priorities above... Actually the Cortex-M port needs `NVIC_SetPriorityGrouping`? Not required but the port assumes all implemented bits for preemption priority; some configs call `NVIC_PriorityGroupConfig(NVIC_PriorityGroup_4)`. Mention as a note: ensure priority grouping gives all bits to preemption priority (no subpriority), otherwise two ISRs at the same preemption priority... Actually FreeRTOS's BASEPRI masking uses the preemption priority; sub-priority doesn't matter for masking. It's fine but a note is harmless. I'll include it as a minor note.

Write the final answer, reasonably detailed but organized. Use headers, code blocks.
</thinking>

# Summary of findings

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend(..., portMAX_DELAY)` called from an ISR (must be `xQueueSendFromISR`) | Critical |
| 2 | `NVIC_SetPriority(ADC_IRQn, 0)` — ISR priority above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | Critical |
| 3 | Queue created with `sizeof(uint32_t)` but fed with a `uint16_t` → 2-byte stack corruption in `ProcessTask` | Critical |
| 4 | ADC interrupt source flag / EOI never cleared → interrupt storm (livelock) | Critical |
| 5 | No `portYIELD_FROM_ISR()` | High |
| 6 | Task stack = 64 words with `sprintf` → stack overflow | Critical |
| 7 | `sampleCount` not `volatile`, unsynchronised, incremented *after* posting | Medium |
| 8 | `sprintf` instead of `snprintf` (unbounded, non-reentrant, pulls in `_vfprintf` + malloc) | Medium |
| 9 | Binary semaphore used as a mutual-exclusion lock → unbounded priority inversion | Medium |
| 10 | No return-value/NULL checks, no `configASSERT`, no malloc-failed / stack-overflow hooks | Medium |
| 11 | `xTaskCreate` result ignored | Medium |
| 12 | IRQ enabled in `main()` before the scheduler is running | Low/Medium |
| 13 | Queue-full (dropped sample) silently mis-counted | Low |
| 14 | `ADC1->DR` read without checking status / IRQ source | Low |
| 15 | `for(;;);` busy-spin instead of `taskDISABLE_INTERRUPTS()`/WFI | Nit |

---

## 1. Blocking API called from an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // ❌
```

**Failure mode:** `xQueueSend()` is the *task* API. If the queue is full it calls `xTaskPlaceOnEventList()` and tries to **block the currently running task** — which is really "whatever task the ADC interrupted". That task's state is silently corrupted (it will be marked blocked while its registers are on the ISR stack), the scheduler state machine is left inconsistent, and `portMAX_DELAY` from interrupt context is meaningless. Many ports trip `configASSERT(xPortIsInterruptSafe())`, but with asserts disabled you get random hangs/corruption. Even when the queue is *not* full, `xQueueSend` uses `taskENTER_CRITICAL()`-style protection that assumes task context.

**Fix:**
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
    droppedCount++;      /* queue full — consumer too slow */
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## 2. ISR priority 0 with `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

```c
NVIC_SetPriority(ADC_IRQn, 0);   // ❌  0 = highest urgency, numerically < 5
```

**Failure mode:** The Cortex-M port protects kernel data structures with `BASEPRI`, which only masks interrupts whose **numerical priority value ≥ 5**. Priority 0 is *not* masked. So the ADC ISR can fire in the middle of `xQueueSendFromISR()`/`xQueueReceive()`/list manipulation performed by another ISR or inside a `taskENTER_CRITICAL()` block, corrupting a queue's linked list (`pxQueue->xTasksWaitingToSend`, `uxMessagesWaiting`, etc.) → hard fault or silently lost/wedged queue. It also breaks the "an ISR at ≥ max-syscall priority can always be deferred by kernel critical sections" invariant that makes the FromISR APIs safe.

**Fix:** set the priority to `configMAX_SYSCALL_INTERRUPT_PRIORITY` or *lower urgency* (numerically larger), e.g. 5…15.

```c
#define ADC_ISR_PRIORITY   configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY   /* 5 */
NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIORITY);
configASSERT(ADC_ISR_PRIORITY >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```
Note the units: `NVIC_SetPriority()` takes *library* units (0–15 for 4 priority bits); `configMAX_SYSCALL_INTERRUPT_PRIORITY` in some FreeRTOS versions is already the shifted hardware value. Use `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` with `NVIC_SetPriority()` to avoid an off-by-shift mistake. Also make sure the priority grouping gives all implemented bits to preemption priority (no sub-priority), and that no task ever runs at a priority numerically below 5.

---

## 3. Queue item-size mismatch → stack corruption

```c
uint16_t v;
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // item = 4 bytes
xQueueSend(adcQueue, &val /* uint16_t */, ...);  // source object = 2 bytes
xQueueReceive(adcQueue, &v /* uint16_t */, ...); // dest object = 2 bytes
```

**Failure mode:** The queue `memcpy`s the *item size* declared at creation. On send it reads 4 bytes from a 2-byte object (2 bytes of garbage / adjacent stack). On receive it **writes 4 bytes into a 2-byte local**, clobbering the 2 bytes past `v` — which in `ProcessTask` is part of the frame next to `buf[]` or a saved register. Result: corrupted `buf`, corrupted frame pointer / LR, or a corrupted `v` high half. Non-deterministic and extremely hard to debug.

**Fix (either):**
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   /* matches the payload */
```
or
```c
uint32_t val = ADC1->DR;   /* keep uint32_t end-to-end */
```
Rule: the type you pass to `xQueueSend/Receive` must be exactly `uxQueueMessagesWaiting`-independent of `uxItemSize`.

---

## 4. Interrupt flag never cleared → interrupt storm

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;      /* read */
    ...                          /* no clear of EOC/SER, no EOI write */
}
```

**Failure mode:** Nothing acknowledges the ADC event. The pending bit stays set, the NVIC re-enters `ADC_IRQHandler` immediately on exit, and the CPU never runs any task (or runs only for a few instructions per IRQ). Combined with bug #3, each entry corrupts 2 more stack bytes, so you get a fast hard fault that *looks* like "random memory corruption". This is the classic "my ISR hogged the CPU" bug.

**Fix:** clear the peripheral source flag (and any DMA/EOC flag) inside the handler, ideally only for the flags you service:
```c
uint32_t sr = ADC1->SR;
if (sr & ADC_SR_EOC) {
    uint16_t val = (uint16_t)ADC1->DR;
    ...
    ADC1->SR = ~ADC_SR_EOC;          /* or IC/EOC clear per your part */
}
```
On parts with an end-of-interrupt register (e.g. `NVIC_ClearPendingIRQ`, or `ICFR`/`ICLR` on some vendors) write it explicitly.

---

## 5. No yield requested from the ISR

**Failure mode:** Even with #1/#2 fixed, `ProcessTask` (priority 2) will not run until the next SysTick if the ISR preempted it or a higher-priority task. Latency up to a full tick, which at typical ADC rates means queue overflows and lost samples.

**Fix:** `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end of the handler (as shown in #1). On Cortex-M this is `portEND_SWITCHING_ISR()`.

---

## 6. 64-word task stack + `sprintf`

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** `xTaskCreate`'s depth is in **words**, so 64 words = 256 bytes total for: TCB-saved context, `buf[64]`, the `_printf`/`_vfprintf` machinery (newlib's `sprintf` alone typically burns 300–800 bytes of stack and may `malloc` a locale/reentrancy structure), plus `SPI_Write`'s frame. Guaranteed stack overflow → FreeRTOS's overflow check (if enabled) scribbles `0xa5a5a5a5` over the stack tail and calls the hook; without the check you corrupt the idle task's stack or the next task's frame. 64 words is also below the usual `configMINIMAL_STACK_SIZE`, so the task can barely enter the blocked state.

**Fix:**
- Size the stack properly (e.g. 256–512 words here), then verify with `uxTaskGetStackHighWaterMark()`.
- Define `configCHECK_FOR_STACK_OVERFLOW = 2` and implement `vApplicationStackOverflowHook()`.
- Better: don't use `sprintf` at all — hand-roll the integer→string conversion, or use `snprintf` with a known-good stack budget.
- Note that `sprintf` also needs heap (`configSUPPORT_DYNAMIC_ALLOCATION` / newlib `_sprintf_r`), which may not be what you want in a small embedded system.

---

## 7. `sampleCount`: not `volatile`, no critical section, wrong ordering

```c
static uint32_t sampleCount;      /* shared ISR/task, no volatile */
...
xQueueSend(...);                  /* consumer may run before this */
sampleCount++;
```

**Failure mode:**
- Without `volatile`, the compiler is free to keep `sampleCount` in a register or hoist the load in `ProcessTask`; with `-O2` the ISR's update may never be observed, or the print may be optimised into a stale/torn value.
- Ordering: the sample is posted to the queue *before* the counter is bumped, so `ProcessTask` can print a `total` that is one (or more) behind the sample it just received. Off-by-one in the "total" field, or a total that's *less* than the number of samples received.
- Reading a non-atomic-updated shared variable without a critical section is a data race in the C sense (UB), even though an aligned 32-bit access on Cortex-M4 is atomic in hardware.

**Fix:**
```c
static volatile uint32_t sampleCount;
...
sampleCount++;                                  /* bump BEFORE posting */
xQueueSendFromISR(...);
...
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;                           /* consistent snapshot */
taskEXIT_CRITICAL();
```
(Or drop the counter and use `uxQueueMessagesWaiting()`/a per-sample sequence number if that's what you actually want to print.)

---

## 8. `sprintf` into a fixed buffer

**Failure mode:** No bound checking. Today `"ADC=65535 total=4294967295\r\n"` fits in 64, but the moment someone adds a field (timestamp, channel count, error string) it overflows `buf` — and with the too-small stack from #6 you've already got a second corruption source. Also, `sprintf` is not reentrant with respect to `errno`/locale state in some libc implementations and may allocate.

**Fix:**
```c
int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
if (n < 0) n = 0;
if (n > (int)sizeof buf) n = (int)sizeof buf;
SPI_Write(buf, n);
```

---

## 9. Binary semaphore used as a mutual-exclusion lock

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** A binary semaphore has **no priority inheritance**. If a high-priority task blocks on `spiLock` held by `ProcessTask` (priority 2) during a multi-millisecond SPI transaction, and a medium-priority task becomes runnable, the high-priority task is blocked behind the medium-priority task for the whole transfer — classic unbounded priority inversion, and it can deadlock the system if the medium task also needs the SPI. A binary semaphore also has no owner, so a bug where a task gives it twice "works" silently instead of being caught.

**Fix:**
```c
spiLock = xSemaphoreCreateMutex();     /* priority inheritance + owner checking */
```
(Requires `configUSE_MUTEXES = 1` and `configUSE_RECURSIVE_MUTEXES` if needed. If an ISR ever touches this lock, use `xSemaphoreGiveFromISR()`.)

---

## 10. No error handling on object creation

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
```

**Failure mode:** If the heap is exhausted (small `configTOTAL_HEAP_SIZE`, or `heap_1` fragmentation), these return `NULL`. The ISR then calls `xQueueSendFromISR(NULL, ...)` → NULL dereference → hard fault, possibly long after boot. `xTaskCreate` failing means the scheduler runs with only the idle task and your system silently does nothing.

**Fix:**
```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock  != NULL);
configASSERT(xTaskCreate(...) == pdPASS);
```
plus `configASSERTDEFINED`, and implement `vApplicationMallocFailedHook()` and `vApplicationIdleHook()`/`traceFAILED` handlers so failures are observable in production.

---

## 11. `xTaskCreate` return value ignored

Same class as #10. Check it, and decide what "no memory" means for your system (usually: enter a safe/restart state, not silently continue).

---

## 12. Interrupt enabled before the scheduler is running

```c
NVIC_EnableIRQ(ADC_IRQn);
xTaskCreate(...);
vTaskStartScheduler();
```

**Failure mode:** Between `NVIC_EnableIRQ()` and `vTaskStartScheduler()` the ADC ISR can fire with the scheduler not running. `xQueueSendFromISR()` before `vTaskStartScheduler()` walks task event lists in an undefined-ish state, and if a conversion is already in flight the very first sample is delivered in a context where nothing can consume it. Also, if `xTaskCreate` failed, you've enabled an interrupt whose consumer doesn't exist.

**Fix:** enable the peripheral interrupt from an initialisation task after the scheduler has started (or at least: create all kernel objects first, clear the pending bit with `NVIC_ClearPendingIRQ()`, and make sure no conversion is in flight):
```c
void InitTask(void *arg) {
    ...
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_EnableIRQ(ADC_IRQn);
    vTaskDelete(NULL);
}
```

---

## 13. Queue-full handling / accounting

**Failure mode:** With a 16-deep queue and a slow `SPI_Write` in the consumer, the queue will fill and samples will be dropped — but `sampleCount` keeps incrementing, so the printed "total" no longer reflects received samples and data loss is invisible.

**Fix:** count drops explicitly (`droppedCount++` when `xQueueSendFromISR` fails), print it, and/or enlarge the queue and shorten the time spent under the SPI lock (e.g. DMA the SPI transfer instead of a blocking `SPI_Write`).

---

## 14. Reading `ADC1->DR` without checking status/source

**Failure mode:** If the handler is shared or is entered spuriously (or before the first conversion completes), you read a stale or reset value and push garbage into the queue; on multi-flag controllers you also re-trigger.

**Fix:** check the status register for the specific flag(s) you service, read `DR` only when data is ready, and handle/clear every other enabled flag.

---

## 15. `for (;;);` after `vTaskStartScheduler()`

**Nit:** This is only reached if the scheduler couldn't start (heap exhausted). Make it explicit and safe:
```c
vTaskStartScheduler();
taskDISABLE_INTERRUPTS();
for (;;) { __WFI(); }   /* or trigger a watchdog reset */
```
And add a watchdog kick in `vApplicationIdleHook()` so a wedged scheduler resets the part instead of hanging.

---

# Corrected version

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"

#define ADC_QUEUE_LEN       16
#define PROC_STACK_WORDS    512                  /* was 64 — way too small */
#define ADC_ISR_PRIORITY    configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY /* 5 */

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

void ADC_IRQHandler(void)
{
    if (ADC1->SR & ADC_SR_EOC) {
        uint16_t val = (uint16_t)ADC1->DR;
        BaseType_t woken = pdFALSE;

        sampleCount++;                                   /* before posting */

        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
            droppedCount++;                             /* queue full */
        }

        ADC1->SR = ~ADC_SR_EOC;                         /* ack, else IRQ storm */
    }
    /* clear any other flags this vector can raise */

    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];
    (void)arg;

    configASSERT(adcQueue != NULL);
    configASSERT(spiLock  != NULL);

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;                        /* atomic snapshot */
            taskEXIT_CRITICAL();

            int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                             v, (unsigned long)total);
            if (n < 0)                    n = 0;
            if (n > (int)sizeof buf)      n = (int)sizeof buf;

            xSemaphoreTake(spiLock, portMAX_DELAY);    /* mutex, not binary sem */
            SPI_Write(buf, n);
            xSemaphoreGive(spiLock);
        }
    }
}

static void InitTask(void *arg)
{
    (void)arg;
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_EnableIRQ(ADC_IRQn);          /* only once scheduler + objects exist */
    vTaskDelete(NULL);
}

int main(void)
{
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));  /* matches payload */
    configASSERT(adcQueue != NULL);

    spiLock  = xSemaphoreCreateMutex();                        /* priority inheritance */
    configASSERT(spiLock != NULL);

    configASSERT(ADC_ISR_PRIORITY >= configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIORITY);

    configASSERT(xTaskCreate(ProcessTask, "proc", PROC_STACK_WORDS, NULL, 2, NULL) == pdPASS);
    configASSERT(xTaskCreate(InitTask,    "init", 256,              NULL, 3, NULL) == pdPASS);

    vTaskStartScheduler();

    taskDISABLE_INTERRUPTS();          /* unreachable unless heap was too small */
    for (;;) { __WFI(); }              /* or: reset */
}
```

Plus in `FreeRTOSConfig.h` / app code:
- `configCHECK_FOR_STACK_OVERFLOW = 2` + `vApplicationStackOverflowHook()`
- `configUSE_MUTEXES = 1`
- `configASSERT(x)` defined (mapping to a breakpoint/watchdog) so the above assertions are live
- `vApplicationMallocFailedHook()` implemented
- Watchdog kick in `vApplicationIdleHook()`

# Rules of thumb this code broke

1. **From an ISR: only `...FromISR()` APIs**, always pass `xHigherPriorityTaskWoken`, always `portYIELD_FROM_ISR()`, never use `portMAX_DELAY`.
2. **ISR priority must be numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`** (i.e. *lower* urgency), because BASEPRI can only mask that range.
3. **Queue item size at creation must equal the size of the object you pass.**
4. **Acknowledge every interrupt source** in the handler.
5. **Shared ISR/task variables: `volatile` + critical section for multi-word/consistent reads**, and update them in a defined order.
6. **Never `sprintf` into a stack buffer on a small task stack**; use `snprintf` and size the stack from measured high-water marks.
7. **Mutual exclusion ⇒ mutex** (priority inheritance), not a binary semaphore.
8. **Check every handle and every `xTaskCreate`/`xQueueCreate` return**, and enable peripheral interrupts only after their consumers exist.