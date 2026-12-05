<thinking>
We need to find every bug. Let's enumerate carefully.

1. `NVIC_SetPriority(ADC_IRQn, 0)` — priority 0 is above (more urgent than) `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`. Calling FreeRTOS "FromISR" API (actually `xQueueSend` even worse) from an interrupt priority above max syscall is illegal — will corrupt kernel data structures / assert. Fix: set NVIC priority to >= 5 numerically (i.e., equal or lower urgency), e.g., 5 or higher number, and use `xQueueSendFromISR` + `portYIELD_FROM_ISR`.

Note also that on Cortex-M4 FreeRTOS requires the priority to be implemented in the bits that matter — need to check configASSERT and the number of priority bits. Also note NVIC_SetPriority takes the priority as a raw value in the "physical" units (left-justified) — FreeRTOS provides `vPortValidateInterruptPriority`. Also the priority grouping must be set.

2. Using `xQueueSend` (blocking version) inside an ISR — blocking API from ISR, will block forever/hard fault, and it's not the ISR variant. Fix: `xQueueSendFromISR`, check `xHigherPriorityTaskWoken` and call `portYIELD_FROM_ISR`.

3. Queue size mismatch: queue created with item size `sizeof(uint32_t)` (4 bytes) but the ISR sends a `uint16_t`. Not strictly a memory error (writing 4 bytes into a 4-byte slot from a 2-byte source reads 2 bytes beyond the local variable `val` on stack — reads uninitialized stack), and receive into `uint16_t v` copies only 2 bytes — on little-endian this "works" but it's fragile/wrong; the top bytes are garbage. Fix: `xQueueCreate(16, sizeof(uint16_t))` and match types. Also consider `configQUEUE_REGISTRY_SIZE`, not needed.

Actually also endianness: reading a uint16 into a uint32 item slot — the copy `memcpy(&pxQueue->uxQueueStorage[...], pvItemToQueue, uxItemSize)` with uxItemSize=4 reads 4 bytes from `&val` — reads 2 bytes past the stack variable. Then receive memcpy copies 4 bytes into `&v` which is 2 bytes → **buffer overflow of 2 bytes on the task's stack** (stack corruption). That's the real bug: `xQueueReceive(adcQueue, &v, ...)` where v is uint16_t and item size 4 → writes 4 bytes into a 2-byte object → stack corruption. Good catch. That's a definite bug.

4. Queue depth 16 with an ADC ISR generating samples faster than the consumer: overflow silently drops (xQueueSend with portMAX_DELAY in ISR is illegal anyway). Should decide policy: use `xQueueOverwrite` if last-value semantics, or check return and count drops. Also `sampleCount` is shared.

5. `sampleCount` shared between ISR and task without protection → data race. On Cortex-M4, a 32-bit aligned increment isn't atomic; also the task reads it non-atomically while formatting. Fix: make it `volatile` at minimum and use a critical section / atomic (e.g., disable interrupts around increment, or use `taskENTER_CRITICAL_FROM_ISR`), or have the task read a copy atomically. Also `sampleCount` is not declared volatile so the compiler can cache it / optimize the loop... In ProcessTask, sprintf reads it once, that's fine, but in the ISR it's fine too. But without volatile, no issue in this particular code? Actually it's read once per iteration in the task and incremented in ISR; no loop-carried dependency, so compiler could still... Practically, need atomicity. Mention volatile too since ISR modifies it.

6. `SPI_Write` — unknown; but the semaphore is created as binary before scheduler start — fine. But `xSemaphoreTake(spiLock, portMAX_DELAY)` then `SPI_Write` — if SPI_Write can block, need to make sure the task blocks (yields) not spins. If SPI_Write is a busy-wait inside a critical section, it defeats preemption. Not enough info; mention as an assumption/possible bug: if SPI_Write is called from an ISR or is non-blocking interrupt-driven, the mutual exclusion assumption is wrong. I'll flag it as a caveat.

7. Task stack size 64 words = 256 bytes — way too small. `sprintf` alone typically needs 100+ bytes plus buffer `buf[64]` (64 bytes = 16 words) plus the context switch frame. Stack overflow → corruption. FreeRTOS `xTaskCreate` stack depth is in words (`StackType_t`). Also `configCHECK_FOR_STACK_OVERFLOW` should be enabled. Fix: give at least 256–512 words and verify with `uxTaskGetStackHighWaterMark`.

8. `sprintf` is unsafe and pulls in heavy library; use `snprintf` with sizeof(buf). Also `%lu` with `uint32_t` — on this platform uint32_t is `unsigned long`? On ARM Cortex-M (newlib/arm-none-eabi), `uint32_t` is `unsigned long`, so `%lu` is fine there, but non-portable; on ILP32 Linux/other it could be `unsigned int`. Recommend `PRIu32` from `<inttypes.h>` or cast to unsigned long. That's a portability nit, mention.

9. Missing NULL checks: `xQueueCreate`/`xSemaphoreCreateBinary` can fail (heap exhaustion) — should check before use, and `xTaskCreate` return value. Also the code doesn't check `adcQueue != NULL` before enabling the ADC IRQ — if creation fails and IRQ fires, NULL handle passed to queue function → hard fault. Better: enable NVIC after creating objects (which it does) but check for NULL.

10. NVIC priority set after/around; ordering: `NVIC_EnableIRQ(ADC_IRQn)` before the scheduler starts — ADC interrupt fires before scheduler starts → `xQueueSend` in ISR before `vTaskStartScheduler` → crash. Actually ADC IRQ is enabled in main before scheduler start; if the ADC is running (hardware enabled elsewhere?), the ISR could fire during initialization. Should ensure the peripheral isn't enabled/generating interrupts until the scheduler is running, or mask the interrupt. Mention.

Also: the ISR is enabled while the queue is only partially... it's created, so fine, but the interrupt priority is 0 which is above max syscall → the critical sections in FreeRTOS (which use priority 5 as BASEPRI) do not mask this interrupt → race between ISR and task on queue structures. That's the key failure mode for bug #1: `xQueueSend` from ISR at priority 0 while a task is mid-operation on the same queue at a critical section protected by BASEPRI=5 → the ISR preempts the critical section and corrupts the queue linked list.

11. Missing `#include`s / not shown, but the code uses `strlen`, `sprintf` without `<string.h>`/`<stdio.h>` — minor.

12. `ProcessTask` never yields otherwise; fine because it blocks on queue. But priority 2 vs others unknown.

13. `configASSERT` should be defined to catch priority violation: `configASSERT(xPortAPICheckIsValid...)` Actually `configASSERT` + `vPortValidateInterruptPriority()`.

14. The ISR reads `ADC1->DR` without clearing the EOC/interrupt flag → infinite interrupt storm. Also possible need to clear OVR flag. This is a hardware bug in the ISR: no flag clear, so the ISR re-fires immediately forever, starving everything. Mention as likely bug depending on hardware (need to check EOI or clear source). Cortex-M automatically clears the CPU-side active bit but the peripheral's flag must be cleared.

15. `portMAX_DELAY` in the ISR is meaningless/illegal.

16. `sampleCount` should probably be printed as the ISR count; race with sprintf. Minor.

17. Potential priority inversion with the binary semaphore and no priority inheritance — if a low-priority task holds the SPI lock and a medium task preempts it while a high task waits. Fix: use a mutex (`xSemaphoreCreateMutex`) for priority inheritance. Binary semaphore created manually can be used as a mutex-ish lock but has no inheritance. Good bug to mention.

18. Missing `vTaskDelete`/cleanup — not a bug.

19. Also `static uint32_t sampleCount` accessed from ISR should be volatile.

20. The queue's "16" might be too small given the rate; also if the producer outpaces consumer, in the fixed version we should decide: overwrite or drop-and-count.

21. `xQueueCreate` uses `pvPortMalloc` from heap — if heap_1 (no free) fine. Not a bug.

22. Also main's `for(;;);` after start scheduler — should ideally call `configASSERT` / vApplicationStackOverflowHook. Minor.

23. Task priority 2 — if the ISR wakes the task and there's a higher-priority task, need yield. Covered in #2.

24. `ProcessTask` signature ok.

25. Also `buf[64]` is on stack of task with 64-word stack — overflow. Combined.

26. Another subtle one: `xSemaphoreTake(spiLock, portMAX_DELAY)` — if SPI_Write never returns or errors, lock leak; if an error path returns early without giving, deadlock. Also if `SPI_Write` blocks internally on another semaphore... mention "ensure give on all paths."

27. Interrupt nesting: if the ADC ISR can preempt other FreeRTOS critical sections... covered.

28. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` — on Cortex-M4 with 4 priority bits implemented (values 0-15 in the top 4 bits), NVIC_SetPriority takes the value pre-shifted (i.e., 0x50). Setting `5` means priority 5 << 4 = 0x50 which is correct if the library expects the raw register value. FreeRTOS's `NVIC_SetPriority` in CMSIS takes the unshifted priority and shifts internally... Let me recall: CMSIS `NVIC_SetPriority_IRQn` for ARMv7-M: `ICSR/SCB`... Actually CMSIS's `NVIC_SetPriority` does: `temp = (__NVIC_PRIO_BITS); ULCPR = (prio << (8 - __NVIC_PRIO_BITS));` So passing 5 with 4 bits gives 0x50. So it's consistent with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 meaning the logical value 5. OK so the numeric units aren't a bug per se, but note that some codebases pass raw shifted values — flag as "check units". Actually FreeRTOS docs say configMAX_SYSCALL_INTERRUPT_PRIORITY must be set as a raw priority value... The FreeRTOS docs say: "The configMAX_SYSCALL_INTERRUPT_PRIORITY must be set ... as a raw, left-justified value" hmm. Let me recall the actual doc: In FreeRTOS-Cortex-M3/M4 docs, section "Static priorities and nested pre-emption": configMAX_SYSCALL_INTERRUPT_PRIORITY must be defined as the raw value, e.g. `#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5` — there's a note: "If the kernel is configured to allow the application to set the priority of any interrupt... " Actually there's a well-known note: "configMAX_SYSCALL_INTERRUPT_PRIORITY ... should be defined as the actual value on the core, i.e., 5 not 0x50". Hmm. I recall FreeRTOS docs: "The configMAX_SYSCALL_INTERRUPT_PRIORITY ... is only permitted to take values between configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY and 15 ... The priority values used by the NVIC ... " I think there's a note about ` NVIC_SetPriority( X, configMAX_SYSCALL_INTERRUPT_PRIORITY )` being valid. FreeRTOS provides `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` = 5 as the "unshifted" value and the kernel internally shifts it. So `NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY)` is fine when using the logical value. I'll note it should be written as `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` for portability, and that priority grouping must be 4-bit priority / 0 bits subpriority (i.e., no sub-priority bits) — actually FreeRTOS requires the priority to not have subpriority bits? FreeRTOS docs: "configMAX_SYSCALL_INTERRUPT_PRIORITY ... the low power ... " Hmm — FreeRTOS on Cortex-M uses BASEPRI which masks based on the high bits only, so sub-priority bits are ignored; that's fine but the assertion `xPortValidateInterruptPriority` checks `ucCurrentPriority >= ucMaxSysCallPriority`. Fine.

Let me also consider: does `xQueueSend` in an ISR from priority 0 with BASEPRI-based critical sections... FreeRTOS `portENTER_CRITICAL` sets BASEPRI to configMAX_SYSCALL_INTERRUPT_PRIORITY (0x50) which masks priorities numerically >= 5, i.e., priorities 5..15. Priority 0 is NOT masked. So the ISR can preempt a critical section → corruption. Exactly.

Also the `portMAX_DELAY` argument to xQueueSend from ISR: the queue implementation will call `vTaskSuspend`/list the current (ISR's "task" = whatever was interrupted) onto a blocked list, and `vTaskPlaceOnEventList` without critical section protection since `xQueueSend` isn't the ISR variant... Actually xQueueSend does enter a critical section? `xQueueGenericSend` calls `vTaskSuspendAll()` and `xTaskResumeAll`, and checks `if( xTaskIsTaskScheduled... )`. It also has `configASSERT( x != NULL )`. In an ISR context it would corrupt the ready lists / suspend scheduler count. Also `portYIELD` from an ISR isn't executed → the task never runs.

Let me also mention that `sampleCount++` in the ISR then read in the task: also the printout is racy but that's cosmetic-ish.

Another: `xQueueReceive` returning pdTRUE but `v` uninitialized if... fine.

Also missing: `adcQueue` created with 16 items but ISR uses portMAX_DELAY meaning if full it would block in ISR. Fix with xQueueOverwriteFromISR or drop counting.

Also `ProcessTask` should handle the case where the queue handle is NULL.

Also `main` doesn't disable interrupts / the watchdog.

Let me also consider `SPI_Write(buf, strlen(buf))` — buf built with sprintf without bounds → potential overflow if sampleCount is huge? "ADC=65535 total=4294967295\r\n" = 5+1+5+1+6+1+10... let's compute: "ADC=" (4) + up to 5 digits + " total=" (7) + up to 10 digits + "\r\n" (2) + NUL = 4+5+7+10+2+1 = 29. So no overflow. Fine, but still recommend snprintf.

Also missing `configASSERT` definition → FreeRTOS asserts silently compile out.

One more: the semaphore `spiLock` is created as binary and taken with portMAX_DELAY — but if `SPI_Write` is interrupt-driven and completes in an ISR that gives the semaphore, that ISR must use `xSemaphoreGiveFromISR`. Unknown.

Also: taking a semaphore then calling SPI_Write which may block — if SPI_Write busy-waits, preemption is lost.

Let me organize the answer:

**Critical bugs (kernel-level):**
1. ISR calls a blocking (non-FromISR) API.
2. ADC interrupt priority 0 < configMAX_SYSCALL_INTERRUPT_PRIORITY 5 → can't call any FreeRTOS API from it; also breaks critical sections.
3. No `portYIELD_FROM_ISR`.
4. Queue item size mismatch → 2-byte stack overflow in the task + garbage read in ISR.
5. `sampleCount` non-atomic, non-volatile.
6. Task stack 64 words — too small for sprintf + 64-byte buffer.
7. No NULL checks / unchecked creation results; IRQ enabled before scheduler starts.
8. No ISR flag clear → interrupt storm (if hardware requires).
9. Queue overflow policy unspecified; portMAX_DELAY meaningless in ISR.
10. Binary semaphore instead of mutex → priority inversion; no error handling on give; leak paths.
11. sprintf → snprintf; %lu vs PRIu32.
12. Missing includes / missing configASSERT / heap hook.
13. `for(;;);` at end of main with no idle hook — minor; should call vTaskEndScheduler or assert.

Also possibly: priority 2 for ProcessTask while others unknown — the ISR-driven task should usually be high priority. Mention.

Also: NVIC priority grouping should be configured so that all 4 bits are priority (e.g., `NVIC_SetPriorityGrouping(0)` for 4-bit implement... FreeRTOS wants no subpriority? Not required but recommended to be consistent).

Also: The stack of the ISR — the ADC ISR uses stack; on Cortex-M with PSP, the ISR uses the process/MSP stack. FreeRTOS by default uses the MSP for interrupts and task stacks for tasks — fine, but stack usage in ISR should be considered. Not a bug.

Also: `sampleCount` used with `%lu` while declared uint32_t — as noted.

Let me write the fixed code.

Fixed code:

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>
#include <inttypes.h>

#define ADC_QUEUE_LEN   16
#define ADC_ISR_PRIO    configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY  /* 5 = lowest allowed */

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;
static volatile uint32_t  droppedCount;

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;
    (void)arg;

    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;          /* reading DR clears EOC */

        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
            droppedCount++;                 /* queue full – pick a policy */
        }
        sampleCount++;                      /* only we touch it except a short CS in the task */
    } else {
        ADC1->SR = ~ADC_SR_OVR;             /* clear spurious/overrun */
    }

    portYIELD_FROM_ISR(woken);
}
```

Hmm — `sampleCount++` in ISR only; the task reads it. Read it atomically by disabling interrupts briefly or just read a 32-bit aligned value (single LDR is atomic on Cortex-M) — actually a single aligned 32-bit load is atomic w.r.t. the ISR on Cortex-M, so reading it with one volatile read is fine. The problem is only if the task does read-modify-write. So reading is fine. But it's still worth noting alignment/atomicity. Also note: if the task needs a consistent snapshot with v, take a critical section.

Task:

```c
void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;
            taskEXIT_CRITICAL();

            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
                int n = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", (unsigned)v, total);
                SPI_Write(buf, (n < (int)sizeof buf) ? (size_t)n : sizeof buf - 1);
                xSemaphoreGive(spiLock);
            }
        }
    }
}
```

main:

```c
int main(void)
{
    NVIC_SetPriorityGrouping(0);  /* or whatever; ensure 4 priority bits, no sub-priority */

    spiLock  = xSemaphoreCreateMutex();   /* priority inheritance */
    configASSERT(spiLock);
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(adcQueue);

    NVIC_DisableIRQ(ADC_IRQn);
    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIO);
    xTaskCreate(ProcessTask, "proc", configMINIMAL_STACK_SIZE * 4, NULL, 2, NULL); /* check return */
    vTaskStartScheduler();
    for (;;);  /* only reached if heap exhausted */
}
```

And enable the ADC IRQ after the scheduler starts (or keep it disabled until then) — e.g., start the ADC in a task after scheduler start, or in an idle/timer callback. Or use `xTaskCreate` then enable. Simplest: enable the peripheral interrupt once the queue exists and the scheduler is running — you can enable the NVIC before the scheduler as long as the ISR only touches the queue via FromISR APIs; but FromISR APIs before the scheduler start are technically problematic (list handling with scheduler not started, `xTaskRemoveFromEventList` etc. — actually FreeRTOS's FromISR functions check `xSchedulerRunning`? Not generally). Safer: don't let the ISR fire before vTaskStartScheduler.

Also add configCHECK_FOR_STACK_OVERFLOW=2, configASSERT, vApplicationMallocFailedHook, vApplicationStackOverflowHook.

Also mention: `uxTaskGetStackHighWaterMark` to size the stack; and FreeRTOSConfig: `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` must be <= configMAX_SYSCALL... etc.

Also `portYIELD_FROM_ISR` in FreeRTOS ≥10 requires the `woken` parameter.

Let me also double check bug: `xQueueCreate(16, sizeof(uint32_t))` with `xQueueReceive(adcQueue, &v)` where v is uint16_t → memcpy of 4 bytes into 2-byte stack object → overwrites 2 bytes above `v` on the stack. Depending on layout could clobber `buf` or the saved registers/canary. Definitely a bug. And in the ISR, sending `&val` (2 bytes) with item size 4 → memcpy reads 4 bytes from `&val`, reading 2 bytes of adjacent stack — garbage in upper half. Since receive copies only the low 2 bytes (little-endian) it appears to work but it's UB-ish and fragile. Good.

Also: is `sampleCount++` a bug given the task reads it? The race is benign-ish for the read, but the read may be torn? No — single aligned 32-bit load is atomic on Cortex-M. But if the task did `sampleCount++` too, it'd be a real race. Still worth flagging as "shared non-volatile variable". Also the ISR can preempt the task in the middle of the `taskENTER_CRITICAL`-less read — fine. I'll present it accurately: needs `volatile` for sure (compiler could reload/sink), and atomicity only matters if both sides modify. Actually one more subtle thing: without volatile, in ProcessTask the compiler is allowed to... it's a static with external-ish linkage? static, so within TU; the ISR is in the same TU, but the compiler doesn't know the ISR modifies it — however there's a function call (sprintf, SPI_Write) between reads, so it must reload. So no practical miscompile here. I'll be precise but note it's a latent bug and bad practice.

Another possible bug: the queue length 16 and consumer throughput — if the ADC ISR rate is high and the task priority low, drops. Fine as a design note.

Also: `xSemaphoreCreateBinary` returns handle that must be given at least once before first take if you intend "available" semantics — no! Binary semaphore created by `xSemaphoreCreateBinary` starts in the **not-available (empty)** state; the first `xSemaphoreTake` will block until someone gives it. That's a real bug! With `xSemaphoreCreateMutex` it starts available. So if SPI_Write is called by this task as the only user, the task will deadlock on the first take because nobody ever gives the binary semaphore. That's a great catch — classic FreeRTOS gotcha.

Yes: `xSemaphoreCreateBinary()` → `xQueueGenericCreate(1, semBINARY_SEMAPHORE_QUEUE_LENGTH, ...)` which creates an empty queue; for counting semaphores the queue length is the initial count. For binary semaphores, `xQueueGenericCreate` with `uxQueueLength == 1` and type binary... let me recall the code:

```c
SemaphoreHandle_t xSemaphoreCreateBinary( void )
{
    xQueueHandle xHandle = xQueueGenericCreate( ( UBaseType_t ) 1, semBINARY_SEMAPHORE_QUEUE_ITEM_LENGTH, ( UBaseType_t ) queueSEMAPHORE_QUEUE_ITEM );
    if ( xHandle != NULL )
    {
        /* Start with the semaphore in the available state. */
        xSemaphoreGive( ( SemaphoreHandle_t ) xHandle );
    }
    return xHandle;
}
```

Hmm, actually in FreeRTOS's `semphr.c`, `xSemaphoreCreateBinary` does give it once so it starts available. Let me double-check. Yes:

```c
SemaphoreHandle_t xSemaphoreCreateBinary( void )
{
SemaphoreHandle_t xHandle = NULL;
xHandle = xQueueGenericCreate( ( UBaseType_t ) 1, semBINARY_SEMAPHORE_QUEUE_ITEM_LENGTH, ( UBaseType_t ) queueSEMAPHORE_QUEUE_ITEM );
if( xHandle != NULL )
{
	/* Start with the semaphore in the available state. */
	xSemaphoreGive( ( SemaphoreHandle_t ) xHandle );
}
return xHandle;
}
```

Yes, that's correct — `xSemaphoreCreateBinary` starts available (the "give" was added long ago; `xSemaphoreCreateBinary` in FreeRTOS starts available, whereas `xSemaphoreCreateCounting` starts empty). OK so that's not a bug. Good thing I checked. But it IS worth mentioning that binary semaphores have no priority inheritance and no "owner", so any task can give it — and if a task is killed/errors while holding it, deadlock. Use a mutex. I'll present it that way, not as a "starts empty" bug.

Let me reconsider whether to mention it as a gotcha. I'll mention priority inheritance and the fact that a binary semaphore isn't owned (so the "lock" can be released by the wrong task, and there's no protection against a task taking it recursively → deadlock).

Also note: recursive take → deadlock; not relevant.

Another item: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means only interrupts with priority number >= 5 may call FreeRTOS API. So the fix is `NVIC_SetPriority(ADC_IRQn, 5)` or higher number.

Also mention: the ADC ISR at priority 0 also means it can preempt FreeRTOS's critical sections AND other ISRs, and `portENTER_CRITICAL` in the kernel won't stop it → even the queue's internal state gets corrupted. And `vPortValidateInterruptPriority()` in the FromISR API would trigger configASSERT if defined — that's how you catch this.

Also missing: `configASSERT` should be defined to catch this.

I should also mention the "for(;;);" in main is fine but you should add `configASSERT(0)` / handle malloc failure.

One more potential: the task never checks whether `SPI_Write` succeeded; and `spiLock` is taken/released around the whole format+write; formatting doesn't need the lock. Minor efficiency, not a bug.

Also `buf` could be declared inside the loop; fine.

Also: `xTaskCreate` stack depth 64 → on many ports `configMINIMAL_STACK_SIZE` is 128 words. So 64 is below minimal. Definitely a bug.

Also: no `configCHECK_FOR_STACK_OVERFLOW`.

Also potential: `ADC_IRQHandler` name must match the vector table startup file name exactly — assume fine.

Also: `sampleCount` never reset/used for anything else — fine.

Also: if the queue is used at ISR and task with the same handle, no issue.

Also worth noting: `portMAX_DELAY` requires `INCLUDE_vTaskSuspend == 1`.

Let me structure the answer:

- Summary table / list of bugs grouped by severity.
- For each: symptom/failure mode, fix.
- Then corrected code.
- Then FreeRTOSConfig.h checklist.

I'll be thorough but organized. Use headers and code blocks. Let me write it.

Count bugs: I'll number them 1..~15.

Critical (will crash/corrupt):
1. ISR calls `xQueueSend()` (non-ISR version) with `portMAX_DELAY`.
2. ADC IRQ priority 0 violates `configMAX_SYSCALL_INTERRUPT_PRIORITY`.
3. Missing `portYIELD_FROM_ISR`.
4. Queue item size mismatch (uint32_t item, uint16_t data) → 2-byte stack corruption on receive + garbage on send.
5. Task stack 64 words → overflow with sprintf + buf[64].
6. `sampleCount` shared, non-volatile, non-atomic.
7. Interrupt enabled/possibly fired before scheduler start.
8. No ISR source flag clearing → interrupt storm.
9. No NULL checks on handle creation; unchecked xTaskCreate; if the heap fails the ISR uses a NULL queue.
10. Queue-full policy undefined; portMAX_DELAY in ISR is illegal, drops silently.
11. Binary semaphore used as a mutex: no priority inheritance, not owned.
12. `sprintf` → `snprintf`; `%lu` vs uint32_t → use PRIu32.
13. Missing includes, configASSERT undefined, no stack-overflow hook / malloc-failed hook.
14. Task priority / blocking design: SPI_Write inside lock may busy-wait → blocks the whole system; if interrupt-driven completion gives the semaphore from an ISR it must be `xSemaphoreGiveFromISR`.
15. Reading `sampleCount` while ISR updates → should take a critical section for a consistent snapshot (and use volatile). (Merge into 6.)
16. `for(;;);` in main with no assert.

Also: `NVIC_SetPriorityGrouping` / priority bits — mention.

Also: the ADC interrupt priority must be >= 5, but also consider that if you have `configLIBRARY_LOWEST_INTERRUPT_PRIORITY`, and FreeRTOS tick priority. Note the tick/pendSV must be at lowest priority. Fine.

Write it out.

For the fixed code, provide a clean version.

I'll also note `portYIELD_FROM_ISR` should be called unconditionally at end of ISR (it checks woken internally).

Let me write.
</thinking>

# Bug Hunt — FreeRTOS ADC/SPI sample

Below, every defect I can find, ordered by severity. For each: **failure mode → fix**.

---

## CRITICAL — will corrupt memory or hard-fault

### 1. Blocking (non-`FromISR`) API called from an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // <-- illegal in an ISR
```

**Failure mode.** `xQueueGenericSend()` is the task-level API. It calls `vTaskSuspendAll()`, may call `vTaskPlaceOnEventList()` / `vTaskSuspend()` on *whatever task happened to be running when the interrupt fired*, manipulates the ready/blocked lists, and issues a `portYIELD` (PendSV) at the end — none of which are safe or meaningful in interrupt context. With `portMAX_DELAY` and a full queue it will link the interrupted task onto the queue's blocked list while that task is *still running*, so the task will "vanish" from the ready list; the scheduler then runs a task that is simultaneously on a blocked list → corrupted lists, stuck scheduler, or a hard fault in `prvxTaskBasedOnStackLimits`/list removal.

**Fix.** Use the `FromISR` variant and never block in an ISR:

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
    /* queue full: apply a policy, see bug #10 */
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

### 2. ADC interrupt priority 0 is above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode.** FreeRTOS on Cortex-M enters critical sections by raising **BASEPRI** to `configMAX_SYSCALL_INTERRUPT_PRIORITY` (numerically 5), which masks priorities 5…15. An interrupt at priority **0 is NOT masked**. So this ISR can fire *in the middle* of a kernel critical section, preempt `taskENTER_CRITICAL()`, and corrupt the queue's internal state, list pointers, or `uxSchedulerSuspended` counter — with interrupts still off in the victim, so the corruption is unrecoverable. This is the #1 cause of "works in the lab, dies randomly" on Cortex-M. The rule is: **only interrupts with a numerically ≥ 5 priority may call any FreeRTOS API**, and `vPortValidateInterruptPriority()` (invoked from the `FromISR` functions) exists precisely to catch this — but it compiles away unless you define `configASSERT`.

**Fix.**

```c
#define ADC_ISR_PRIO  configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY   /* 5, not 0 */
NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIO);
```

Also: configure `NVIC_SetPriorityGrouping()` so all implemented priority bits are preemption priority (no sub-priority bits), and set the tick/`PendSV`/`SVC` to the lowest numeric priority. Verify the value's units — `NVIC_SetPriority()` takes the logical (unshifted) value, and with 4 implemented bits, `5` becomes `0x50`.

---

### 3. No `portYIELD_FROM_ISR()` after waking a higher-priority task

**Failure mode.** If `ProcessTask` has higher priority than whatever was interrupted, the ISR returns, the interrupted task keeps running, and the freshly-unblocked task never runs until the next tick. Adds up to a tick of latency to every sample, and under load the queue overflows.

**Fix.** Call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken);` unconditionally at the end of the handler (it's a no-op when the flag is `pdFALSE`). Note that pre-FreeRTOS-10 `portYIELD_FROM_ISR()` took no argument — with modern kernels the `woken` parameter is mandatory.

---

### 4. Queue item size doesn't match the data → 2-byte stack overflow

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // 4-byte slots
xQueueSend(adcQueue, &val, ...);                 // val is uint16_t
xQueueReceive(adcQueue, &v, ...);                // v is uint16_t  <-- writes 4 bytes!
```

**Failure mode.** `xQueueReceive()` does `memcpy(pvBuffer, slot, uxItemSize)` — it copies **4 bytes into a 2-byte object**. That's a 2-byte overwrite of whatever sits above `v` in `ProcessTask`'s stack frame (another local, a saved register, or the stack canary). Symptom: random corruption in `buf[]` or a stack-overflow assert, with no obvious cause. On the send side, `memcpy` reads **4 bytes from a 2-byte stack variable**, so the upper half of every queue item is garbage (it happens to "work" on little-endian because only the low 2 bytes are ever read back — pure luck, and it breaks the moment the item size is fixed on one side only).

**Fix.** Make them match:

```c
adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
```
(If you want to widen the value later, do it in both places at once, or use a `uint32_t` in both places.)

---

### 5. Task stack of 64 words is far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode.** `xTaskCreate`'s depth is in `StackType_t` **words** (4 bytes), so 64 words = 256 bytes. `ProcessTask` alone has a 64-byte `buf`, plus `sprintf` (which on newlib typically burns 100–300 bytes of stack, more with `%lu`), plus `strlen`, plus the exception frame pushed by the first context switch. The task overflows its stack on the first sample, silently corrupting the heap or the adjacent TCB/control block. `xTaskCreate`'s return value is also discarded, so you won't even know if creation failed.

**Fix.** Give it real room and check the result:

```c
configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
```

Then measure and trim with `uxTaskGetStackHighWaterMark()`, and enable:

```c
#define configCHECK_FOR_STACK_OVERFLOW  2
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcName) { taskDISABLE_INTERRUPTS(); for(;;); }
```

---

### 6. Interrupt can fire before the scheduler is running

```c
NVIC_EnableIRQ(ADC_IRQn);
xTaskCreate(...);
vTaskStartScheduler();
```

**Failure mode.** If the ADC peripheral is already converting (enabled in `SystemInit`/earlier code, or a prior boot state), the very first sample interrupts *before* `vTaskStartScheduler()`. The `FromISR` queue function then touches scheduler lists while the scheduler isn't initialized, and the PendSV request is either lost or fires into an unprepared context. Even with the priority fixed, the queue API is not safe to call before the scheduler starts.

**Fix.** Keep the IRQ disabled (and/or the peripheral disabled) until after the scheduler is up — e.g. start the ADC from a task, or from an idle/timer callback:

```c
NVIC_DisableIRQ(ADC_IRQn);
NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIO);
...
vTaskStartScheduler();
/* inside a task, once everything exists: */
ADC_Start();  NVIC_EnableIRQ(ADC_IRQn);
```

---

### 7. No interrupt-source flag clear → interrupt storm

```c
void ADC_IRQHandler(void) { uint16_t val = ADC1->DR; ... }
```

**Failure mode.** Nothing here clears the peripheral's EOC/OCR flag (unless the specific IP auto-clears on DR read — most don't; STM32's ADC needs an EOC check/clear and OVR handling). The pending flag stays set, the handler re-enters immediately forever, the main loop never runs, and the watchdog resets the board. The Cortex-M only clears the *NVIC* active bit, not the peripheral's flag.

**Fix.** Read/clear the actual source, and handle overrun:

```c
if (ADC1->SR & ADC_SR_EOC) { val = (uint16_t)ADC1->DR; ... }
else { ADC1->SR = ~ADC_SR_OVR; }   /* clear spurious source so we don't spin */
```
(Verify against your specific IP's reference manual; also confirm `ADC_IRQHandler` matches the vector-table name in the startup file exactly.)

---

## CORRECTNESS / DATA-RACE BUGS

### 8. `sampleCount` is shared, non-`volatile`, non-atomic

```c
static uint32_t sampleCount;      // written by ISR, read by task
```

**Failure mode.**
* Missing `volatile`: the compiler is free to cache/sink/hoist the accesses (it doesn't know the ISR touches it); today it survives only because there's a function call in between — a latent miscompile waiting for an optimization change or an inlined `SPI_Write`.
* `sampleCount++` is a non-atomic read-modify-write. It's only *currently* safe because the ISR is the sole writer, but the moment the task also touches it (or a second IRQ source appears), the Cortex-M's non-atomic `LDR/ADD/STR` loses increments.
* The value printed is not a consistent snapshot with `v` (cosmetic, but it makes the log lie).

**Fix.**

```c
static volatile uint32_t sampleCount;

/* in ProcessTask, for a consistent snapshot: */
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
```
A single aligned 32-bit load is atomic on Cortex-M, so a lone read is fine — but declare it `volatile` regardless, and keep the ISR the only writer (or use a critical section / `LDREX-STREX` if that changes).

---

### 9. No NULL checks on object creation; unchecked `xTaskCreate`

**Failure mode.** `xQueueCreate`/`xSemaphoreCreateMutex`/`xTaskCreate` return NULL/`errFAILED` when the heap is exhausted. If `adcQueue` is NULL and the ADC ISR fires, you pass a NULL handle into the queue code → NULL dereference → hard fault, with `adcQueue` looking fine in the debugger because you never checked. Also, `vTaskStartScheduler()` returns only on heap exhaustion — the `for(;;);` after it hangs silently with no diagnostics.

**Fix.**

```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock  != NULL);
configASSERT(xTaskCreate(...) == pdPASS);
```
plus `vApplicationMallocFailedHook()`, and replace the trailing `for(;;);` with `configASSERT(0); for(;;);`.

---

### 10. Queue-full behaviour is undefined

**Failure mode.** A 16-deep queue fed by an ISR and drained by one task at task priority 2 will overflow if the consumer is ever delayed (SPI block, another task, flash erase). Right now the overflow path is "call the blocking API from an ISR", which is bug #1. Even after the fix, `xQueueSendFromISR` returning `errQUEUE_FULL` is ignored, so samples vanish with no counter and no diagnostic.

**Fix.** Pick a policy explicitly:
* **Drop + count:** check the return value, increment `droppedCount`, print it periodically.
* **Last-value-wins (control loops):** use a 1-deep queue with `xQueueOverwriteFromISR()` / `xQueuePeek()` — no drops, always the newest sample.
* **Never lose data:** size the queue from `sample_rate × worst_case_consumer_latency`, and raise the consumer's priority.

---

### 11. A binary semaphore is being used as a mutex

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode.** A binary semaphore has **no owner** and **no priority inheritance**:
* Any task can `xSemaphoreGive` a lock it never took — a bug in one task silently unlocks another.
* No inheritance ⇒ classic **priority inversion**: low-priority task holds SPI, is preempted by a medium task, high-priority task blocks on SPI → the high task waits behind the medium one indefinitely.
* If the holder is deleted or returns early on an error path without giving, every other task deadlocks forever (`portMAX_DELAY`).

**Fix.** Use a mutex, and guarantee the give on every path:

```c
spiLock = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);
...
if (xSemaphoreTake(spiLock, pdMS_TO_TICKS(100)) == pdTRUE) {
    SPI_Write(...);
    xSemaphoreGive(spiLock);
} else { /* SPI unavailable: drop sample, count it */ }
```
A bounded timeout plus a failure path also removes the deadlock-on-error risk.

---

### 12. `sprintf` into a fixed buffer + wrong format specifier

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode.**
* `sprintf` has no bounds checking; it also drags in a large, non-reentrant-friendly library implementation and blows the task stack (see bug #5).
* `%lu` with a `uint32_t` is only correct because `uint32_t` happens to be `unsigned long` on `arm-none-eabi` newlib. It is not portable (on ILP32 targets `uint32_t` is `unsigned int`), and some toolchains warn or misprint. `%u` with a promoted `uint16_t` is fine, but be explicit.
* `strlen(buf)` re-walks the string; you already know its length.

**Fix.**

```c
#include <inttypes.h>
int n = snprintf(buf, sizeof buf, "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, total);
if (n > 0) SPI_Write(buf, ((size_t)n < sizeof buf) ? (size_t)n : sizeof buf - 1);
```
(Or hand-roll a tiny integer formatter and drop `stdio` entirely.)

---

## DESIGN / HYGIENE

### 13. `SPI_Write` semantics are assumed, not verified

**Failure mode.** Two hidden traps: (a) if `SPI_Write` busy-waits on TX flags while holding `spiLock`, it blocks preemption for the whole transfer — the very thing you're multitasking to avoid; (b) if the SPI completion is interrupt-driven and the ISR gives the semaphore, that ISR **must** use `xSemaphoreGiveFromISR` + `portYIELD_FROM_ISR`, and the SPI IRQ must also obey the priority rule from bug #2. Also, the format step doesn't need the lock — only the bus transaction does.

**Fix.** Make the lock cover only the bus access; if the driver is DMA/interrupt-driven, replace the semaphore with a proper "bus busy" completion notification and document who may call `SPI_Write` from where.

### 14. `configASSERT` is presumably undefined; no diagnostics hooks

**Failure mode.** With `configASSERT` undefined, every `configASSERT` in the kernel — including the `vPortValidateInterruptPriority()` check that would have caught bug #2 instantly — is compiled out. You lose the cheapest possible bug detection.

**Fix.**

```c
#define configASSERT(x) if(!(x)) taskDISABLE_INTERRUPTS(); for(;;);
#define configCHECK_FOR_STACK_OVERFLOW 2
#define configUSE_MALLOC_FAILED_HOOK 1
```
plus `vApplicationStackOverflowHook()` and `vApplicationMallocFailedHook()`.

### 15. Missing includes / `INCLUDE_vTaskSuspend` dependency

`<stdio.h>`, `<string.h>`, `<inttypes.h>`, `"FreeRTOS.h"`, `"queue.h"`, `"semphr.h"` are all needed; and `portMAX_DELAY` requires `INCLUDE_vTaskSuspend == 1`. Minor, but it's what makes the file compile at all.

### 16. Task priority 2 is arbitrary for a data-driven task

**Failure mode.** If the ADC rate is high and anything else runs at ≥ 2, the queue drains slower than it fills. **Fix.** Set the consumer priority from the latency requirement (typically one of the highest application priorities), and size the queue accordingly.

---

## Corrected version

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <inttypes.h>

#define ADC_QUEUE_LEN        16
#define ADC_ISR_PRIO         configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY /* 5, NOT 0 */
#define PROC_TASK_STACK      256                     /* words */
#define PROC_TASK_PRIO       3

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;                    /* a MUTEX, not a binary sem */
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;

    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;                   /* also clears the source flag */

        if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
            droppedCount++;                        /* explicit overflow policy */
        }
        sampleCount++;                             /* ISR is the only writer */
    } else {
        ADC1->SR = ~ADC_SR_OVR;                    /* clear spurious/overrun */
    }

    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg)
{
    (void)arg;
    char buf[64];

    for (;;) {
        uint16_t v;
        uint32_t total;

        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) continue;

        taskENTER_CRITICAL();
        total = sampleCount;
        taskEXIT_CRITICAL();

        if (xSemaphoreTake(spiLock, pdMS_TO_TICKS(100)) == pdTRUE) {
            int n = snprintf(buf, sizeof buf,
                             "ADC=%" PRIu16 " total=%" PRIu32 " drop=%" PRIu32 "\r\n",
                             v, total, droppedCount);
            if (n > 0) {
                SPI_Write(buf, ((size_t)n < sizeof buf) ? (size_t)n : sizeof buf - 1);
            }
            xSemaphoreGive(spiLock);
        } else {
            droppedCount++;                        /* never leak the lock */
        }
    }
}

int main(void)
{
    NVIC_SetPriorityGrouping(0);                   /* all bits = preemption priority */

    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));   /* item size matches! */
    configASSERT(spiLock  != NULL);
    configASSERT(adcQueue != NULL);

    NVIC_DisableIRQ(ADC_IRQn);                    /* don't let it fire pre-scheduler */
    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIO);
    configASSERT(xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK,
                             NULL, PROC_TASK_PRIO, NULL) == pdPASS);

    vTaskStartScheduler();                        /* returns only on heap exhaustion */

    configASSERT(0);
    for (;;);
}

/* Start the ADC (and its IRQ) from a task now that the scheduler is running: */
void AdcStartTask(void *arg)
{
    (void)arg;
    ADC_Init();
    ADC_EnableInterrupts();
    NVIC_EnableIRQ(ADC_IRQn);
    vTaskDelete(NULL);
}
```

---

## One-line summary

The killer trio is **#2 (IRQ priority 0 above `configMAX_SYSCALL_INTERRUPT_PRIORITY`)**, **#1 (blocking `xQueueSend` from an ISR)**, and **#4 (4-byte queue item vs. 2-byte `uint16_t` receive)** — together they guarantee random queue/stack corruption. **#5 (64-word stack + `sprintf`)** and **#7 (uncleared IRQ flag)** are the ones that will make it never boot at all rather than misbehave.