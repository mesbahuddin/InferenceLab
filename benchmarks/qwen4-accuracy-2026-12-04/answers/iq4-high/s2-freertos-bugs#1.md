<thinking>
The user wants a thorough bug hunt in this FreeRTOS code. Let me enumerate carefully.

Given: Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5.

Bugs:

1. **ADC IRQ priority 0 is above the max syscall priority** — calling xQueueSend from an interrupt at priority 0 is illegal. FreeRTOS API calls from ISRs must be at or below (numerically >=) configMAX_SYSCALL_INTERRUPT_PRIORITY (5). Priority 0 means it cannot be masked by the kernel's critical sections, so it can corrupt kernel data structures / race with critical sections. Fix: NVIC_SetPriority(ADC_IRQn, 5) (or higher number, lower priority). Also note Cortex-M4 priority implementation: NVIC priority bits — configMAX_SYSCALL_INTERRUPT_PRIORITY must be configured with the correct shift. Also on Cortex-M, priority 0 is the highest; if FreeRTOS is configured with 4 priority bits (or 3, or 8), the value 5 in the config register is shifted. But conceptually: set to 5 or above number.

Also worth noting: configMAX_SYSCALL_INTERRUPT_PRIORITY must be set before scheduler start / any interrupt enabled; and on Cortex-M the config value must be the raw shifted value.

2. **Wrong stack size / buffer overflow**: ProcessTask stack 64 words = 256 bytes on Cortex-M (StackType_t is uint32_t). buf[64] plus locals plus saved registers plus FreeRTOS context will overflow. Minimum stack sizes: configMINIMAL_STACK_SIZE; typical need ~128-256 words. Fix: increase to at least 256 words (and check with uxTaskGetStackHighWaterMark / configCHECK_FOR_STACK_OVERFLOW).

Also xTaskCreate priority 2 — need to check it's less than configMAX_PRIORITIES; fine but arbitrary. Not really a bug.

3. **Queue element size mismatch**: queue created with sizeof(uint32_t) = 4 bytes but the ISR sends a uint16_t (2 bytes) and the task receives into a uint16_t. xQueueReceive copies 4 bytes into a 2-byte variable → 2-byte stack buffer overflow, and it will also read garbage. Actually more precisely, xQueueSend copies sizeof(item) from the sender's buffer: reads 2 bytes beyond &val (stack over-read) and xQueueReceive writes 4 bytes into a 2-byte stack slot → overflow. Fix: use sizeof(uint16_t) for the queue and uint16_t receive variable (or make everything uint32_t).

4. **xQueueSend with portMAX_delay in an ISR** — must use xQueueSendFromISR / xQueueSendToBackFromISR, and must pass xHigherPriorityTaskWoken, then portYIELD_FROM_ISR() at the end. portMAX_DELAY in an ISR is illegal (it would try to block an interrupt / use vTaskSuspendAll semantics; FreeRTOS asserts/misbehaves). Fix: BaseType_t woken = pdFALSE; xQueueSendFromISR(adcQueue, &val, &woken); ... portYIELD_FROM_ISR(woken);

Also note: on Cortex-M FreeRTOS, xQueueSendFromISR is a macro mapping to xQueueGenericSendFromISR. Fine.

5. **ADC DR read without clearing the EOC/overrun flag** — infinite interrupt storm / repeated interrupt. Need to clear the end-of-conversion flag (or read SCCSR / clear via write-1-to-clear), or disable the interrupt when done. Failure mode: IRQ fires continuously, task never runs (starvation) or ISR re-enters. Also, if there's overrun, reading DR twice might return the same or need proper sequence. Fix: clear the flag in the ISR.

Also missing: ADC1->DR read may need volatile; ADC1 registers are volatile already.

6. **sampleCount is a non-volatile uint32_t shared between ISR and task, accessed non-atomically**: 
   - Missing `volatile` → compiler may cache in register / optimize the read out of the loop in ProcessTask, so "total=" may never update or be constant.
   - The task reads it non-atomically while the ISR increments: on Cortex-M4, a single 32-bit aligned load/store is atomic at the bus level, so read-modify-write in the ISR is not torn, but the task's read is fine actually — read is a single load. Hmm, but the ISR does read-modify-write (sampleCount++) — that's fine as no task modifies it. The real problems: missing volatile, and the value printed is racy/nonsensical relative to v (ordering: ISR increments after sending, so the task may print total before or after increment). Also the task's use is unsynchronized with respect to the queue item — the count doesn't correspond to the item. Fix: make it volatile; or better, encapsulate the sample and count in one struct sent through the queue; or guard with critical section if multiple writers.
   Actually careful: there could be a torn read only if the write were multi-instruction non-atomic. `sampleCount++` compiles to LDR/ADD/STR — single word aligned access is atomic w.r.t. interrupts on Cortex-M. So the read is not torn. But strictly it's a data race on the C level (undefined behavior) — worth mentioning. Primary bug: missing volatile.

7. **Binary semaphore misuse**: 
   - xSemaphoreCreateBinary() creates an empty semaphore; the task takes it with portMAX_DELAY before anyone gives it → ProcessTask blocks forever on the first sample, SPI never writes. Failure mode: deadlock at startup. Fix: either create with xSemaphoreCreateMutex() (correct primitive for mutual exclusion), or give the binary semaphore at init (xSemaphoreGive) to make it "available".
   - Even if given at init: binary semaphores have no priority inheritance → priority inversion possible with another task. Use mutex (xSemaphoreCreateMutex) for mutual exclusion of a shared resource like SPI. But mutexes must not be used from ISRs (not used here, fine).
   - Also no error checking of creation return (NULL if heap exhausted) → passing NULL handle: FreeRTOS with configASSERT would assert; otherwise it corrupts the list.

8. **sprintf with %lu for uint32_t**: On ARM (newlib/embedded), `uint32_t` is `unsigned long` for some configs but `unsigned int` on others (arm-none-eabi newlib: uint32_t is unsigned long? Actually for arm-none-eabi, uint32_t is `unsigned long` in older newlib? Let me think: In arm-none-eabi-gcc, `__UINT32_TYPE__` is `long unsigned int`? For arm-none-eabi, int32_t is `long` — hmm. Actually arm-none-eabi-gcc defines `__INT32_TYPE__` as `long int`? Let's check: For ARM Cortex-M (arm-none-eabi), `unsigned int` and `unsigned long` are both 32-bit. newlib's stdint.h: `typedef unsigned long uint32_t`? In arm-none-eabi newlib, `__uint32_t` is defined via `__INT32_TYPE__`. I recall that for arm-none-eabi-gcc, `int32_t` is `long int`. Hmm, actually I believe on arm-none-eabi, `__INT32_TYPE__` is `long int` for the arm-elf target historically but `int` for... Let me not overclaim. The safest statement: `%lu` is not guaranteed correct for uint32_t; use `%" PRIu32 "` from `<inttypes.h>` or cast to unsigned long / use `%u` with unsigned int. The failure mode is a mismatch producing garbage output or, with some printf implementations, consuming an extra word from varargs (arg misalignment) — that's the more serious issue. Since it's the last arg here, it mostly matters for correctness. Also note the mismatch is undefined behavior per the standard.

Also `sprintf(buf, "ADC=%u ...")` with `v` being uint16_t promoted to int — `%u` expects unsigned int; the promoted int is fine in practice (same representation) but strictly should be %u with unsigned or cast. Minor.

9. **sprintf unbounded → buffer overflow risk**: "ADC=65535 total=4294967295\r\n" is 8 + 11 + ... let's count: "ADC=" (4) + 5 digits + " total=" (7) + 10 digits + "\r\n" (2) = 4+5+7+10+2 = 28 + NUL = 29. Fits in 64. So not an overflow in practice, but buf[64] with sprintf is still fragile; better snprintf. Mention as hardening, not a bug per se. Actually with stack of 64 words, buf[64] alone = 16 words = 25% of stack. The overflow bug (#2) is the real one.

10. **strlen called on the buffer produced by sprintf** — fine but redundant; SPI_Write length mismatch. Minor. Could use return of sprintf. Not a bug.

11. **Missing NVIC priority grouping / configASSERT config, configLIBRARY_MAX_SYSCALL...**: Related to #1. Also, on Cortex-M the FreeRTOS config `configMAX_SYSCALL_INTERRUPT_PRIORITY` must be set as the *hardware* priority value shifted to the top bits; if you write 5 while the config expects e.g. 0x28 (5<<5 for 3-bit... ) — mention that the value must be set using configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY / configMAX_SYSCALL_INTERRUPT_PRIORITY macros consistently, and that NVIC_SetPriority takes the unshifted value. Also NVIC_SetPriority(ADC_IRQn, 0) sets the highest possible priority — this preempts everything including FreeRTOS critical sections (which use BASEPRI). Also note: if FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY = 5, then priority 0 interrupts can preempt the kernel and also can preempt other ISRs that call FreeRTOS APIs.

12. **The queue is created before... fine.** But: creating objects before the scheduler starts is fine. Missing NULL checks. Also missing heap size check.

13. **Priority of ProcessTask = 2 while the queue give from ISR might need to wake it → handled by yield (bug #4).**

14. **ADC ISR reads DR before checking whether conversion is ready/valid** — related to #5.

15. **No `volatile` on queue handles?** They're initialized before scheduler start and never changed, so not needed. Skip. Actually they're read in ISR and task; not modified → fine.

16. **`xTaskCreate` stack depth type**: passing 64 as u BaseType_t stack depth — if configMINIMAL_STACK_SIZE is e.g. 128, this violates the minimum. Mention.

17. **Potential deadlock**: taking spiLock while blocked on... no.

18. **If ADC IRQ fires faster than the consumer, the queue overflows** — xQueueSendFromISR returns pdFAIL when full and samples are silently dropped. Need to decide policy: overflow counting, or drop. With portMAX_delay you can't block in an ISR. Mention as a design bug: no overflow handling, no xQueueSendToBackFromISR result check. Also 16-deep queue with a 64-byte-formatted SPI write per sample likely overflows.

19. **Missing portYIELD / context switch from ISR** — covered.

20. **sampleCount++ placed after the queue send** — ordering bug: the task may print total before the increment corresponding to that sample; also if the ISR is preempted... actually the task can't run before the ISR finishes unless... The task can't preempt the ISR. But the ISR sends first then increments, so the printed count includes the current sample only if the task runs after the ISR completes — which is true if yield happens at ISR exit. But if using a yield-from-ISR at end, it's after increment. Still, logically the counter isn't tied to the item. Recommend bundling.

21. **Reading `sampleCount` in ProcessTask without disabling interrupts** — for a single 32-bit aligned variable, it's atomic; but if the code later changes to 64-bit or two variables, it breaks. Mention as fragile rather than a hard bug.

22. **No stack overflow hook / configCHECK_FOR_STACK_OVERFLOW** — hardening.

23. **`for(;;);` after vTaskStartScheduler** — fine.

24. **ADC IRQ handler name/signature** — void ADC_IRQHandler(void) is fine.

25. **Missing `portMAX_DELAY` misuse also means queue send in ISR would... ** covered.

26. **The semaphore isn't given anywhere else / SPI_Write may block** — if SPI_Write blocks on another semaphore inside, no issue.

27. **Binary semaphore as "mutex" but the ISR doesn't touch it** — ok.

28. **`v` uninitialized if receive fails** — guarded by pdTRUE check. Fine.

29. **Alignment/ABI: `SPI_Write(buf, strlen(buf))`** — fine.

30. **On Cortex-M4, if the project uses freeRTOSConfig with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 but configKERNEL_INTERRUPT_PRIORITY (PendSV/SysTick) must be lowest (15)**. Not shown, but worth flagging: SysTick/PendSV must be set to the lowest priority; not in this snippet though.

31. **`sampleCount` type uint32_t printed with %lu** — covered.

32. **ADC queue length 16 × 4 bytes = fine.**

33. **Missing `configASSERT` for ISRs checking that the calling priority is legal** — FreeRTOS has xPortAssertIfCalledFromISR... mention that with configASSERT() defined and configASSERT defined in the ISR check (xPortSysTickHandler / vPortValidateInterruptPriority), this would trip an assertion at runtime. Good teaching point: enabling configASSERT would catch bug #1 (it checks the current priority is maskable).

Let me also consider: `xQueueSend(adcQueue, &val, portMAX_DELAY)` in ISR — additionally, xQueueSend calls vTaskSuspendAll/xTaskResumeAll and taskYIELD_IF_USING_PREEMPTION — inside an ISR that would corrupt. Also the yield inside would attempt PendSV etc. Definitely illegal.

Another: the queue creation with sizeof(uint32_t)=4 while the ISR passes a pointer to a 2-byte object — also alignment: &val is uint16_t on stack, could be 2-byte aligned; FreeRTOS copies with memcpy so it's fine byte-wise but over-reads. Actually xQueueGenericSend uses memcpy(pxQueue->pxBuffer, pvItemToCopy, (size_t)pxQueue->uxItemSize) — reading 4 bytes from a 2-byte stack object. Then receive memcpy's 4 bytes into the 2-byte variable → overwrites 2 adjacent bytes of the task stack. That's the concrete corruption: clobbers part of `v`'s neighbor (could be `buf` or saved registers).

Let me also think about whether there's a bug with `xSemaphoreCreateBinary` returning a handle used before scheduler start — fine.

Another potential: NVIC_EnableIRQ before the ADC ISR priority set? No, priority set first. Good. But interrupt enabled before scheduler start — the ADC interrupt could fire during initialization before adcQueue exists? adcQueue is created before enabling. OK. But if the ADC is already running/converting, the ISR could fire immediately after EnableIRQ — adcQueue is valid by then. Fine.

But: the ISR could fire *before* the scheduler starts, and xQueueSendFromISR with a yield request while the scheduler isn't running — that's OK-ish (portYIELD_FROM_ISR sets PendSV pending, which fires after scheduler start... actually PendSV pending before scheduler start could cause problems, FreeRTOS handles it since PendSV handler checks). Not a real bug. Skip or mention briefly.

Another real bug: `buf` is not static and is on a 64-word stack — already covered.

Also: `sprintf` is not thread-safe with respect to locale/reentrancy? It's reentrant unless using locks. Fine.

Also missing: `#include` — not a bug.

Also: `SPI_Write` is called with the SPI lock held; if SPI_Write itself is interrupt-driven or uses a semaphore given from an ISR, fine.

One more: **The task holds the mutex while doing a long formatted print** — performance, not a bug.

Also: **priority 2 for ProcessTask** — if there's no other task, fine.

Let me also consider **`configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` and Cortex-M4 with 4 priority bits implemented (16 levels)**: 5 is a valid raw value. Should be `NVIC_SetPriority(ADC_IRQn, 5)`. Also note the "0" also conflicts with... on some devices priority 0 is reserved for the highest-priority fault-ish uses; not a bug.

Also worth noting: if configMAX_SYSCALL_INTERRUPT_PRIORITY is 5 but the ADC needs low latency, consider decoupling: ISR pushes to queue only, no problem.

Now let's also mention: `xQueueSend` in ISR from priority 0 → if it triggers a context switch (PendSV) the scheduler would switch to ProcessTask in the middle of the ISR... Actually the yield would set PendSV pending, and the PendSV would run at the exception return after the ISR → the task would run and could take the queue item; then the ISR continues and increments sampleCount after the task read it — race. Covered.

Let me now organize the answer:

**Structure**: 
- Section A: Fatal bugs (guaranteed to break) 
- Section B: Correctness/race bugs
- Section C: Hardening / missing checks

Each with: what's wrong, failure mode, fix. Then a corrected code listing.

Let me write the corrected code.

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>
#include <inttypes.h>

#define ADC_QUEUE_LEN      16
#define SPI_BUF_LEN        64
#define PROC_TASK_STACK    (configMINIMAL_STACK_SIZE * 2)   /* >= 256 words recommended */
#define ADC_ISR_PRIORITY   5   /* == configMAX_SYSCALL_INTERRUPT_PRIORITY */

typedef struct {
    uint16_t value;
    uint32_t total;   /* snapshot of counter, taken in the ISR */
} adc_msg_t;

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;

void ADC_IRQHandler(void)
{
    adc_msg_t msg;
    BaseType_t woken = pdFALSE;

    msg.value = (uint16_t)ADC1->DR;
    ADC1->SR = ...;              /* clear EOC / overrun flag -- device specific */

    sampleCount++;
    msg.total = sampleCount;    /* publish atomically with the data */

    if (xQueueSendFromISR(adcQueue, &msg, &woken) != pdTRUE) {
        /* queue full: sample dropped on purpose (count it if you care) */
    }

    portYIELD_FROM_ISR(woken);
}
```

Hmm — careful: writing sampleCount and reading it in the ISR is fine. But if other code also increments it, need a critical section. Note that.

ProcessTask:

```c
void ProcessTask(void *arg)
{
    adc_msg_t msg;
    char buf[SPI_BUF_LEN];

    for (;;) {
        if (xQueueReceive(adcQueue, &msg, portMAX_DELAY) != pdTRUE)
            continue;

        if (xSemaphoreTake(spiLock, portMAX_DELAY) != pdTRUE) { /* unexpected */ }

        int n = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n",
                         (unsigned)msg.value, msg.total);
        if (n > 0) {
            if ((size_t)n < sizeof buf) SPI_Write(buf, (size_t)n);
        }
        xSemaphoreGive(spiLock);
    }
}
```

main:

```c
int main(void)
{
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(adc_msg_t));
    spiLock  = xSemaphoreCreateMutex();
    configASSERT(adcQueue && spiLock);

    /* Priority must be numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
    NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_EnableIRQ(ADC_IRQn);

    if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) != pdPASS) {
        for (;;);   /* heap too small */
    }
    vTaskStartScheduler();
    for (;;);
}
```

Also mention: set PendSV and SysTick to lowest priority (15), define configASSERT, configCHECK_FOR_STACK_OVERFLOW=2, and verify configMAX_SYSCALL_INTERRUPT_PRIORITY is written with the right bit-shift (vPortValidateInterruptPriority).

Also a note about `configMAX_SYSCALL_INTERRUPT_PRIORITY` being 5 meaning ISRs with priority 0–4 must never call FreeRTOS APIs; priority 5 and above (5..15) may.

Also mention: if you need the ADC ISR at priority 0 for timing, then you cannot call FreeRTOS from it — you'd need to use a lock-free ring buffer with a critical section, or defer processing.

Also: DMA double-buffer alternative.

Let me also mention potential bug: NVIC_SetPriority on Cortex-M takes the unshifted value but FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY is stored pre-shifted (as hardware value). Actually in FreeRTOS's ARM_CM port, `configMAX_SYSCALL_INTERRUPT_PRIORITY` in FreeRTOSConfig.h is defined as `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS)`. So if the user writes 5 literally and the port expects the shifted value, portMAX... The check in vPortValidateInterruptPriority compares `ulCurrentPriority >= ulMaxSyscallInterruptPriority` where both are shifted. And NVIC_SetPriority expects the unshifted value. So this is a classic gotcha worth mentioning: you must set the ADC to configMAX_SYSCALL_INTERRUPT_PRIORITY's *library* (unshifted) equivalent, i.e. use `configMAX_SYSCALL_INTERRUPT_PRIORITY` only if you pass it as-is... Hmm. Let me be careful.

In FreeRTOS 10 / ARM_CM3_F: FreeRTOSConfig.h:
```
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5  // some older versions
```
Actually older versions (pre-9.x for CM3): `#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5` — no shift, and the code uses `ulMaxSyscallInterruptPriority = configMAX_SYSCALL_INTERRUPT_PRIORITY | (configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0xFF)`? Let me recall the actual ARM_CM4F port.

Modern FreeRTOS (V10.3+) ARM_CM4F:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY      ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY )
```
Hmm no. Let me recall portmacro.h in FreeRTOS-Kernel/ARM_CM4F:

```c
#ifndef configMAX_SYSCALL_INTERRUPT_PRIORITY
    #define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0xFF ) )
#endif
```

Hmm, actually I recall in the modern kernel:
```c
/* In this port, to use NVIC priority masking ... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS) )  -- older
```

Newer (V10.4+ / V11) FreeRTOS-Kernel/portmacro.h for ARM_CM4F:
```c
    /* If configMAX_SYSCALL_INTERRUPT_PRIORITY is not defined by the application
    ... */
    #ifndef configMAX_SYSCALL_INTERRUPT_PRIORITY
        #define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0x000000FFUL ) )
    #endif
```
Hmm, I'm not 100% sure. Actually I'm fairly confident the modern version is:

```c
/* Upward priority increment (that is towards 0) from the lowest interrupt priority... */
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0xFF ) )
```
Wait — in V10.3.x, portmacro.h ARM_CM4F had:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5  /* in FreeRTOSConfig.h, shifted */
```
I recall FreeRTOSConfig.h for CM4F typically:
```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5
```
and portmacro.h:
```c
#define configKERNEL_INTERRUPT_PRIORITY ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
#define configMAX_SYSCALL_INTERRUPT_PRIORITY ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << ( 8 - configPRIO_BITS ) )
```
Yes! I'm fairly confident that in the ARM_CM ports, FreeRTOSConfig.h defines `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (the unshifted "library" number, e.g., 5) and portmacro.h derives the shifted `configMAX_SYSCALL_INTERRUPT_PRIORITY`. Hmm, but actually the docs say "configMAX_SYSCALL_INTERRUPT_PRIORITY ... set to 5" and the ARM_CM4F FreeRTOSConfig.h from the download pack:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5 /* or the equivalent, shifted */
```

Let me check my memory of the actual file from FreeRTOS/Demo/... For CM4F, FreeRTOSConfig.h has:
```c
#define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5
```
Hmm, and `configMAX_SYSCALL_INTERRUPT_PRIORITY` is defined in portmacro.h as `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | (configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0xFF)`? That would be 5 | (15 & ~0xFF) = 5. Hmm with 8 priority bits and full byte priorities, that gives 5. With 4 bits and 3-bit shift, configLIBRARY_LOWEST = 0xFF... 

I think the accurate statement (FreeRTOS-Kernel, ARM_CM4F portmacro.h, V10.4+/V11):
```c
    /* Keep the default for configMAX_SYSCALL_INTERRUPT_PRIORITY ... */
    #ifndef configMAX_SYSCALL_INTERRUPT_PRIORITY
        #define configMAX_SYSCALL_INTERRUPT_PRIORITY    ( configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY | ( configLIBRARY_LOWEST_INTERRUPT_PRIORITY & ~0x000000FFUL ) )
    #endif
```
Hmm, honestly the details vary. To be safe, I'll say: "In the ARM_CM4F port, `configMAX_SYSCALL_INTERRUPT_PRIORITY` in FreeRTOSConfig.h is normally derived from `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` via the `<< (8 - configPRIO_BITS)` shift in portmacro.h; `NVIC_SetPriority()` takes the *unshifted* value. So pass `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (or the shifted value only if your port defines it that way) — the important thing is that the number you give NVIC_SetPriority is on the same scale as configMAX_SYSCALL_INTERRUPT_PRIORITY's library value."

Hmm, but the prompt says "configMAX_SYSCALL_INTERRUPT_PRIORITY = 5", so I'll treat 5 as the unshifted library-level value and say NVIC_SetPriority(ADC_IRQn, 5) — but with a caveat note about the shift so the answer is accurate and useful. Actually to keep it simple and correct: I'll say set it to 5 (or higher number), and add a footnote that in many CM4F configs the macro is stored pre-shifted, so use configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY if available, and verify with vPortValidateInterruptPriority()/configASSERT.

Also, the priority of 0 for the ADC: even the "0" value — note that on Cortex-M with BASEPRI-based critical sections, priority 0 interrupts are not masked at all, so they can preempt FreeRTOS's critical sections → data structure corruption. Also priority 0 can preempt the SysTick handler and other ISRs that call FreeRTOS APIs.

One more thing: `sampleCount` non-volatile in ISR — the ISR reads/writes a global; compiler must treat it as memory since its address... actually a global can't be cached across function calls, but within the ISR, the compiler could keep it in a register... For a global accessed in a function that could be called multiple times, the compiler must reload from memory at the start of each call (no cross-call caching without LTO/whole-program assumptions). The real risk is in ProcessTask: `sampleCount` read inside the loop — the compiler could hoist the load out of the loop since nothing in the loop (from its perspective) modifies it... but `xQueueReceive`, `sprintf` are external calls, so it must reload. So missing volatile is more of a "correctness/UB + fragile" issue than a guaranteed break. Still worth listing. I'll state it accurately: it's UB, and with LTO or if the loop body doesn't call opaque functions, the read could be hoisted. Better: use volatile + atomic access patterns, or a task notification / atomic.

Also mention `sampleCount` overflow/wraparound after 2^32 — trivial.

Let me also double check: is there a bug in that `xQueueReceive` blocks the task forever if the queue is empty, and the ADC ISR never runs because the ADC isn't configured? Out of scope.

Another: `SPI_Write(buf, strlen(buf))` sends a length computed after formatting; fine.

Another: There's no check that ProcessTask's stack usage... covered.

Another: `xTaskCreate(..., 64, ...)` — 64 is `stack_depth` in words; FreeRTOS's `configMINIMAL_STACK_SIZE` on CM4F is 128 or 80. Passing 64 will trip configASSERT in some versions? There's no assert on stack depth in xTaskCreate... Actually there is: `configASSERT( pxTopOfStack != NULL );` and in xTaskGenericCreate there's no minimum-depth assert. But some ports have `#if configMINIMAL_STACK_SIZE > ...`. Not an assert. Fine — but there IS a concern: vTaskStartScheduler creates the IDLE task with configMINIMAL_STACK_SIZE; heap must be big enough.

Another subtle bug: **no `portYIELD_FROM_ISR` also means if the ADC ISR makes ProcessTask (priority 2) ready while a higher... no, it's the only task.** Still needed generally.

Another: The task priority 2 vs. queue notification — fine.

Another possible bug: **`adcQueue` used from the ISR is declared non-const static; if the ISR fires before `xQueueCreate` completes...** covered: NVIC_EnableIRQ comes after creation. But note: if the ADC peripheral is already converting and its IRQ flag is already pending from before (e.g., after a reset/warm boot), the IRQ could fire the instant you enable it — adcQueue is valid, fine. But if you had enabled the IRQ earlier, the ISR would dereference a NULL queue handle. Worth a note: create all objects, then enable interrupts. It's done correctly here. I'll mention it as "correct here, but be aware."

Hmm, but one thing: they call NVIC_EnableIRQ(ADC_IRQn) *before* the scheduler starts. If an ADC interrupt fires and the ISR calls a FreeRTOS API, FreeRTOS objects exist, but the scheduler isn't running. xQueueSendFromISR while the scheduler is suspended/not started: FreeRTOS handles this (it's fine as long as the queue exists). But with portMAX_DELAY/xQueueSend (the illegal version), it would try to remove a task from the ready list etc. Anyway.

Also: **`ProcessTask` never yields voluntarily; if the queue is empty it blocks — fine.**

Now, one more consideration: the mutex + SPI: if the ADC ISR priority is 5 and SPI uses a lower-priority ISR, fine.

I should also flag: **`sprintf` on a task with a tiny stack + newlib's printf may pull in ~1KB of stack.** Reinforces #2.

And: **`char buf[64]` allocated per iteration in the loop** — fine.

Let me write the final answer with clear numbering, grouped by severity, each with failure mode and fix, then a rewritten version. Keep it organized but thorough. Use headers and code blocks. Not too long-winded per item but complete.

I'll aim for a well-structured response:

1. Critical bugs (table-ish summary then details)
2. Details per bug
3. Fixed code
4. Checklist of things to verify

Let me count bugs and number them 1..N:

**Critical / guaranteed failure**
1. FreeRTOS API called from an ISR whose priority (0) is above configMAX_SYSCALL_INTERRUPT_PRIORITY (5).
2. xQueueSend() used in an ISR instead of xQueueSendFromISR() with portMAX_DELAY.
3. No xHigherPriorityTaskWoken / portYIELD_FROM_ISR().
4. Queue item size mismatch: created with sizeof(uint32_t), sent/received as uint16_t → stack corruption.
5. Binary semaphore created empty and never given → deadlock; also wrong primitive (should be mutex) → priority inversion.
6. Task stack 64 words with a 64-byte sprintf buffer → stack overflow.

**Correctness / races**
7. ADC end-of-conversion flag never cleared → interrupt storm (or the ISR runs on a stale value).
8. sampleCount not volatile and shared between ISR/task; also updated after the queue send so the printed count doesn't correspond to the sample.
9. Queue-full condition ignored / no overflow policy (and portMAX_DELAY is meaningless in an ISR).
10. `%lu` with uint32_t → UB / wrong output.
11. No NULL checks on handle creation / xTaskCreate; no configASSERT.
12. sprintf instead of snprintf (hardening).

**Design notes**
13. If the ADC really needs priority 0, don't call FreeRTOS from it — use a lock-free ring buffer or DMA double-buffer.
14. PendSV/SysTick priorities must be lowest; ensure the config shift.

That's a good list. Write it up.

For bug 4, let me be precise about the mechanism:
- `xQueueCreate(16, sizeof(uint32_t))` → uxItemSize = 4.
- `xQueueSend(adcQueue, &val, ...)` → `memcpy(&pxQueue->uxMessagesInQueue... , pvItemToCopy, 4)` — reads 4 bytes from a 2-byte stack object → reads 2 bytes of adjacent stack (harmless-ish garbage but formally UB).
- `xQueueReceive(adcQueue, &v, ...)` → memcpy(&v, ..., 4) → writes 4 bytes into a 2-byte stack slot → clobbers 2 bytes of whatever follows `v` (which the compiler may have placed adjacent to `buf` or saved registers/return address). Failure: corrupted locals, random crashes, hard faults.
- Also endianness: on little-endian, v gets the low 2 bytes correctly, so it "sort of works" while corrupting. Good detail.

Fix: create the queue with the actual message type; keep the ISR and task in agreement (compile-time enforcement via a typedef).

For bug 5, note: xSemaphoreCreateBinary() gives a semaphore in the *empty* (not available) state, unlike a "counting" semaphore. So the first xSemaphoreTake blocks forever unless something gives it. Fix options: (a) xSemaphoreGive right after creation (works as a "resource is free" token, but no priority inheritance), or (b) xSemaphoreCreateMutex() — correct for mutual exclusion, has priority inheritance and no ISR use. Note mutexes cannot be used from ISRs and must not be given/taken recursively... and mutex from a task requires DEPENDENT DRIVERS... fine.

Also note: with a mutex, xSemaphoreTake from a task, xSemaphoreGive from the same task — fine.

Also note the deadlock: the ADC ISR fills the queue and the task blocks forever on the empty semaphore → queue fills → samples dropped, SPI silent. Also, since ProcessTask blocks on spiLock before... wait, it takes spiLock after receiving a sample. So it receives one item then blocks forever. Yes.

For bug 6: stack depth 64 words = 256 bytes. On Cortex-M4F, the initial frame pushed by the port (xTaskCreateStatic→prvAddNewTaskToReadyList → pxPortInitialiseStack) reserves space for R4-R11, LR, PC, xPSR = 8 regs... plus the exception frame of 8 words (R0-R3, R12, LR, PC, xPSR) = 32 bytes on top. Plus ProcessTask's locals: buf[64] = 64 bytes, v (2-4), plus alignment, plus the call to sprintf which in newlib can use hundreds of bytes to a couple KB. Guaranteed overflow → corrupts the IDLE task's stack or the heap → mysterious crashes. Fix: ≥ 256 words (512 bytes minimum; 512-1024 words if using printf), enable configCHECK_FOR_STACK_OVERFLOW=2 and a vApplicationStackOverflowHook, measure with uxTaskGetStackHighWaterMark().

Good. Also mention: `char buf[64]` could be made `static` to save stack if only one task uses it, but that's not ISR-safe.

For bug 7: On STM32-style ADCs you must clear EOC (or read SCCSR / DMA flag); if not cleared, the ISR re-enters immediately forever → the CPU is stuck in the ISR, ProcessTask starves, watchdog may fire. Also if you use continuous mode with overrun, you must handle OVR. Fix: clear the flag; or use timer-triggered/DMA.

For bug 9: the ISR must decide: drop newest, drop oldest (overwrite), or block-free overflow counter. With FromISR you can't block. Suggest a policy + dropped counter, and size the queue based on the worst-case consumer rate.

For bug 10: use PRIu32 or cast: `(unsigned long)sampleCount` with `%lu`, or `%u` with `(unsigned)`.

Also mention that `sprintf` with `%u` and an `int`-promoted uint16_t is fine in practice.

I'll include the fixed code.

One more possible bug I should mention: `NVIC_SetPriority(ADC_IRQn, 0)` also makes the ADC preempt the FreeRTOS SysTick and PendSV — which is fine only if the ADC ISR never touches FreeRTOS; but it also means the ADC ISR can preempt another ISR that's calling a FreeRTOS API (if any), which is exactly the corruption scenario. Also priority 0 leaves no headroom.

Alright. Also mention configASSERT will catch #1/#2 via vPortValidateInterruptPriority (it checks that the ISR's priority is >= max syscall, and that the call came from an allowed ISR). Actually xPortAssertIfCalledFromISR... In FreeRTOS there's `configASSERT` in queue.c: `configASSERT( xTaskIsSchedulerRunning || ... )`? There's `configASSERT( pxQueue->u.xQueue.xTasksWaitingToSend.pvQueueOwner ... )`. The relevant one: in queue.c xQueueGenericSend: `configASSERT( !( ( xQueue... ) ) )` and importantly `configASSERT( !( ( xSchedulerRunning != pdFALSE ) && ( xTaskGetSchedulerState() == taskSCHEDULER_RUNNING ) && ( xPortIsInsideInterrupt() ) ) )` — yes: `configASSERT( ( xTaskGetSchedulerState() != taskSCHEDULER_RUNNING ) || ( xPortIsInsideInterrupt() == pdFALSE ) )`. So configASSERT would catch calling xQueueSend from an ISR. Good, mention that.

Write the answer now. Use markdown headers, keep each bug tight: **Bug**, **Why it fails**, **Fix**.
</thinking>

# Bug Hunt

## Summary

| # | Severity | Bug |
|---|----------|-----|
| 1 | Fatal | FreeRTOS API called from an ISR at priority 0 (< `configMAX_SYSCALL_INTERRUPT_PRIORITY`) |
| 2 | Fatal | `xQueueSend(..., portMAX_DELAY)` in an ISR instead of `xQueueSendFromISR` |
| 3 | Fatal | Queue item size mismatch: created for 4 bytes, sent/received as 2 bytes |
| 4 | Fatal | Binary semaphore created empty → `ProcessTask` deadlocks on the first sample |
| 5 | Fatal | Task stack of 64 words with a 64-byte `sprintf` buffer |
| 6 | High | ADC end-of-conversion flag never cleared → interrupt storm |
| 7 | High | `sampleCount` shared ISR/task, not `volatile`, updated after the queue send |
| 8 | High | Wrong primitive for mutual exclusion (binary semaphore, no priority inheritance) |
| 9 | Medium | Queue-full condition ignored; no overflow policy |
| 10 | Medium | `%lu` used for `uint32_t` |
| 11 | Medium | No NULL/error checking on object creation or `xTaskCreate` |
| 12 | Low | `sprintf` instead of `snprintf`; missing `configASSERT`/overflow hooks |

---

## Bug 1 — ISR priority 0 vs. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

**Failure mode.** On Cortex-M, FreeRTOS critical sections mask interrupts with BASEPRI up to `configMAX_SYSCALL_INTERRUPT_PRIORITY`. Priority 0 is the *highest* possible priority and is **never masked**. So `ADC_IRQHandler` can preempt the kernel *in the middle of* a critical section — e.g. between the unlink and relink of a task in a ready-list — and corrupt FreeRTOS's internal linked lists. Symptoms are random: tasks vanishing from the ready list, `pvOwner` corruption, hard faults in `vTaskSwitchContext`, or a queue whose list pointers point at garbage. Priority 0 also preempts SysTick/PendSV and any *other* ISR that legitimately calls a FreeRTOS API.

Note this is the class of bug that `configASSERT()` catches at runtime: `xQueueGenericSend` asserts `xPortIsInsideInterrupt() == pdFALSE`, and `vPortValidateInterruptPriority()` rejects ISRs above the syscall ceiling.

**Fix.** Give the ADC an interrupt priority numerically **≥ 5** (i.e. lower urgency):

```c
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); /* == 5 */
```

Two caveats:
* In the ARM_CM4F port, `configMAX_SYSCALL_INTERRUPT_PRIORITY` is often stored **pre-shifted** (`<< (8 - configPRIO_BITS)`), while `NVIC_SetPriority()` takes the **unshifted** value. Use `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` if your kernel version provides it, and make sure both sides of the comparison are on the same scale.
* PendSV and SysTick must be at the *lowest* priority (15), otherwise they'll violate the same rule in reverse.

If the ADC genuinely needs priority 0 for timing reasons, then **it must not call FreeRTOS at all** — use a lock-free SPSC ring buffer written by the ISR, or DMA in double-buffer/ping-pong mode with a completion semaphore (see the note at the end).

---

## Bug 2 — `xQueueSend(..., portMAX_DELAY)` inside an ISR

**Failure mode.** Three separate problems in one line:

1. `xQueueSend()` is the *task* version. It calls `vTaskSuspendAll()`/`xTaskResumeAll()` and `taskYIELD_IF_USING_PREEMPTION()`, and may block the *current* task. There is no "current task" in an ISR — the ISR is running on someone's stack. Blocking logic executes against the wrong TCB.
2. `portMAX_DELAY` is meaningless/illegal from an interrupt: an ISR cannot block, so if the queue is full the function either hangs spinning with the scheduler suspended or returns a failure nobody checks.
3. No `xHigherPriorityTaskWoken` handling, so if the queue goes from empty to non-empty the woken `ProcessTask` never runs until the next tick (up to 1 ms of added latency, and total loss of determinism).

**Fix.**

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;

if (xQueueSendFromISR(adcQueue, &msg, &xHigherPriorityTaskWoken) != pdTRUE) {
    /* queue full — see Bug 9 */
}
...
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

(`portYIELD_FROM_ISR` is Bug 3; it must be the last thing in the handler.)

---

## Bug 3 — Missing `portYIELD_FROM_ISR()`

**Failure mode.** Even with `xQueueSendFromISR`, without the yield request the context switch is deferred until PendSV/SysTick fires. If the ADC ISR runs just after SysTick, `ProcessTask` sleeps for almost a full tick — and if the system is tickless or the tick is slowed for power, effectively forever.

**Fix.** Call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end of every ISR that touches a kernel object. On CM4F this just sets `ICSR[PENDSVSET]`; the switch happens at exception return.

---

## Bug 4 — Queue item size mismatch (`sizeof(uint32_t)` vs `uint16_t`)

**Failure mode.** `xQueueCreate(16, sizeof(uint32_t))` sets `uxItemSize = 4`. FreeRTOS copies exactly `uxItemSize` bytes with `memcpy`:

* **Send side:** `memcpy(queueSlot, &val, 4)` reads 4 bytes from a 2-byte stack object → over-reads 2 bytes of neighbouring stack (formally UB, harmless garbage in practice).
* **Receive side:** `memcpy(&v, queueSlot, 4)` writes **4 bytes into a 2-byte stack slot** → clobbers the 2 bytes the compiler placed next to `v`. Depending on the layout that's the low half of `buf`, a saved register, or padding before the return address. Result: corrupted output strings, occasional hard faults, and a bug that appears and disappears when you change unrelated code.

Because Cortex-M is little-endian, `v` gets the right value — so it "works" while silently smashing the stack. That's what makes this one nasty.

**Fix.** Create the queue with the size of the object you actually pass, and make the type impossible to get out of sync:

```c
typedef struct { uint16_t value; uint32_t total; } adc_msg_t;

adcQueue = xQueueCreate(16, sizeof(adc_msg_t));   /* one type, used everywhere */
```

---

## Bug 5 — Binary semaphore created empty → guaranteed deadlock

**Failure mode.** `xSemaphoreCreateBinary()` creates the semaphore in the **not-available (empty)** state — unlike a counting semaphore, which starts at zero and is immediately "takeable". Nothing in this program ever calls `xSemaphoreGive(spiLock)`. So the first time `ProcessTask` receives a sample it calls `xSemaphoreTake(spiLock, portMAX_DELAY)` and blocks **forever**. The ADC ISR keeps filling the 16-slot queue, then samples are silently dropped, and the SPI output never produces a single byte.

**Fix.** Two options:

```c
/* Option A — correct primitive for mutual exclusion */
spiLock = xSemaphoreCreateMutex();

/* Option B — keep the binary semaphore but seed it as "resource free" */
spiLock = xSemaphoreCreateBinary();
configASSERT(xSemaphoreGive(spiLock));
```

Prefer **A**: a mutex has priority inheritance and ownership tracking. See Bug 8.

---

## Bug 6 — Task stack of 64 words is far too small

**Failure mode.** On Cortex-M, `stack_depth` is in **words** (4 bytes), so 64 words = **256 bytes**. That must hold:

* 32 bytes of hardware exception frame (R0–R3, R12, LR, PC, xPSR) + the 8 registers the port pre-loads in `prvPortInitialiseStack`;
* `buf[64]` — 64 bytes, i.e. **25 % of the entire stack** for one local;
* `v`, alignment padding, saved registers;
* everything `sprintf` needs. newlib's `vfprintf`/`_svfprintf_r` is notoriously stack-hungry (hundreds of bytes to >1 KB depending on format specifiers and locale).

Result: the stack grows down into the heap or the neighbouring TCB/IDLE stack. Classic symptom is a corrupt `pxNext`/`uxTaskNumber` in the idle task or a hard fault with an unrecoverable PC, appearing after an unknown number of samples.

**Fix.**

```c
#define PROC_TASK_STACK  (configMINIMAL_STACK_SIZE * 4)   /* start at 512 words */
xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK, NULL, 2, NULL);
```

Then verify empirically with `uxTaskGetStackHighWaterMark()`, and in `FreeRTOSConfig.h`:

```c
#define configCHECK_FOR_STACK_OVERFLOW  2
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) { for(;;); }
```

Also check that `configTOTAL_HEAP_SIZE` can actually satisfy this task **plus** the idle task plus the queue plus the semaphore, or `xTaskCreate` returns `errCOULD_NOT_ALLOCATE_REQUIRED_MEMORY` and you never notice (Bug 11).

---

## Bug 7 — ADC status flag never cleared → interrupt storm

**Failure mode.** The handler reads `ADC1->DR` but never clears the end-of-conversion (or overrun) flag. On essentially every ADC peripheral the flag is what *generates* the interrupt request. Clearing is not automatic on a plain register read (it is on some DMA/flag-clear-by-read designs, but you cannot rely on it). The IRQ re-asserts the instant you return from the handler, so:

* the CPU is permanently inside `ADC_IRQHandler` and `ProcessTask` never runs at all;
* the queue overflows immediately;
* if the ADC is in single-conversion mode you keep re-reading a stale `DR` value;
* with a watchdog enabled, the system resets.

**Fix.** Clear the source of the interrupt in the handler (device-specific — write-1-to-clear `SR`/`ICR`, or read `SCCSR`-style status register), and handle overrun:

```c
uint16_t val = (uint16_t)ADC1->DR;
ADC1->SR = ADC_SR_EOC | ADC_SR_OVR;   /* W1C — check your RM */
```

Also: if the ADC is free-running/continuous, consider DMA into a circular buffer with half/complete-transfer interrupts instead of one interrupt per sample — that removes the per-sample latency problem entirely.

---

## Bug 8 — `sampleCount`: shared ISR/task data, not `volatile`, published out of order

**Failure mode.** Three issues:

1. **Not `volatile`.** Accessing a non-volatile object from both an ISR and a task without synchronization is undefined behaviour. If the value is only ever *read* in `ProcessTask`, an optimizing compiler (especially with LTO) is entitled to hoist the load out of the `for(;;)` loop, so `total=` would print a constant. It happens to work today only because the intervening external calls force a reload.
2. **Torn/stale publication.** A single aligned 32-bit load/store is atomic on Cortex-M4, so you don't get a torn word — but the value you print is not tied to the sample you print. The ISR does `xQueueSend` *before* `sampleCount++`, and (with Bug 3 fixed) yields at the end of the ISR, so the counter has usually been incremented — but the ordering is accidental, not designed. If you ever add a second producer, `sampleCount++` (LDR/ADD/STR) becomes a genuine lost-update race.
3. **Wraparound** after 2³² samples is silently unhandled (minor).

**Fix.** Snapshot the counter *inside* the ISR and ship it with the data, so the task never touches shared state:

```c
static volatile uint32_t sampleCount;   /* ISR-private if only one producer */
...
sampleCount++;
msg.value = val;
msg.total = sampleCount;   /* published atomically with the sample */
```

If more than one context ever increments it, guard the read-modify-write:

```c
taskENTER_CRITICAL_FROM_ISR();  /* or __disable_irq()/__enable_irq() */
sampleCount++;
local = sampleCount;
taskEXIT_CRITICAL_FROM_ISR();
```

Better still, for a pure counter, use a task notification or an atomic type (`atomic_uint` from C11) rather than a bare global.

---

## Bug 9 — Wrong primitive for mutual exclusion: binary semaphore has no priority inheritance

**Failure mode.** A binary semaphore used as a mutex suffers unbounded priority inversion. If a low-priority task grabs `spiLock`, then a mid-priority task becomes runnable, and then `ProcessTask` (high priority) blocks on the lock, `ProcessTask` is held off for the entire duration of *all* mid-priority work plus the low-priority task's SPI transaction — even though the resource holder is the lowest-priority task and could otherwise run immediately. On a system with tight SPI deadlines this shows up as missed transactions that vanish under load.

There is also no ownership check, so nothing stops a task from giving a lock it doesn't hold (corrupting the wait list), and recursive take-by-owner deadlocks silently.

**Fix.** Use `xSemaphoreCreateMutex()` for anything that guards a resource against *tasks*. (Mutexes must **not** be used from ISRs — that's fine here, `ADC_IRQHandler` doesn't touch `spiLock`. If you ever need an ISR to signal a resource release, use a binary/counting **semaphore**, not a mutex.)

---

## Bug 10 — Queue-full / overflow policy is undefined

**Failure mode.** A 16-deep queue drained by one task that does a `sprintf` + blocking `SPI_Write` per sample will overflow: the SPI transaction is the slowest thing in the pipeline, so the producer outruns the consumer. `xQueueSendFromISR` returns `pdFAIL` and the sample is dropped **silently** — you lose data with no indication, and you can't detect the loss by inspecting the output because the counter (Bug 8) is derived from the *producer*.

**Fix.** Decide a policy explicitly and instrument it:

```c
if (xQueueSendFromISR(adcQueue, &msg, &woken) != pdTRUE) {
    droppedCount++;              /* volatile, or read-modify-write in critical section */
    /* alternative: drop-oldest via xQueueOverwrite/xQueueSendToBackFromISR handling */
}
```

Size the queue from the worst case: `depth ≥ (ISR rate) × (worst-case consumer service time)`. If you must never lose a sample, use DMA into a large circular buffer and let the task copy out of it, rather than relying on queue depth.

---

## Bug 11 — `%lu` for a `uint32_t`

**Failure mode.** `uint32_t` is `unsigned long` on some toolchains and `unsigned int` on others (`%lu` vs `%u` both being 32-bit here). Passing the wrong width to a variadic function is undefined behaviour; most printf implementations just interpret the same word, so you get away with it — but the format is wrong, and if this format string is ever extended or the width changes, printf will read the wrong number of vararg slots and every subsequent field becomes garbage.

**Fix.**

```c
#include <inttypes.h>
snprintf(buf, sizeof buf, "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", msg.value, msg.total);
```

or cast explicitly: `"... total=%lu\r\n", (unsigned long)msg.total`.

---

## Bug 12 — No error checking, no diagnostics enabled

**Failure mode.** `xSemaphoreCreateBinary`, `xQueueCreate`, and `xTaskCreate` can all fail (heap exhaustion) and return `NULL`/`errCOULD_NOT_ALLOCATE_REQUIRED_MEMORY`. The code passes the result straight through: `xQueueReceive(NULL, ...)` dereferences a NULL `Queue_t`, and `ProcessTask` never runs at all if the task creation failed — you get a system that looks alive and does nothing.

**Fix.**

```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock  != NULL);
configASSERT(xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK, NULL, 2, NULL) == pdPASS);
```

and in `FreeRTOSConfig.h`:

```c
#define configASSERT(x) if (!(x)) taskDISABLE_INTERRUPTS(); for(;;);
#define configCHECK_FOR_STACK_OVERFLOW 2
#define configUSE_MALLOC_FAILED_HOOK 1
```

Enabling `configASSERT` is what would have caught Bugs 1, 2, and 5 at the first sample instead of in the field.

---

## Minor / hardening

* **`sprintf` → `snprintf`.** Today the longest output ("ADC=65535 total=4294967295\r\n\0" = 29 bytes) fits in `buf[64]`, but only by luck. Use `snprintf(buf, sizeof buf, ...)` and send `strlen(buf)` (or the return value, clamped to `sizeof buf`).
* **`SPI_Write(buf, strlen(buf))`** recomputes the length; use the `snprintf` return value (guarded for `>= sizeof buf`, which signals truncation).
* **Object creation before enabling interrupts** — this snippet gets it right (`NVIC_EnableIRQ` comes after `xQueueCreate`). Keep it that way: if a stale pending ADC IRQ fired before `adcQueue` existed, the ISR would dereference a NULL handle.
* **`vTaskStartScheduler()` never returns** unless the heap can't create the idle task; the trailing `for(;;);` should ideally trigger a recoverable error, not spin silently.
* **Task priority 2** is arbitrary — make sure it's below anything that must meet the SPI deadline and below `configMAX_PRIORITIES`.

---

## Corrected code

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <inttypes.h>
#include <string.h>

#define ADC_QUEUE_LEN      32                 /* sized from rate x service time */
#define ADC_ISR_PRIORITY   5                  /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
#define SPI_BUF_LEN        64
#define PROC_TASK_STACK    (configMINIMAL_STACK_SIZE * 4)

typedef struct {
    uint16_t value;
    uint32_t total;                           /* counter snapshot, taken in the ISR */
} adc_msg_t;

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;         /* written only by the ADC ISR */

void ADC_IRQHandler(void)
{
    adc_msg_t  msg;
    BaseType_t woken = pdFALSE;

    msg.value = (uint16_t)ADC1->DR;
    ADC1->SR  = ADC_SR_EOC | ADC_SR_OVR;      /* clear the interrupt source (W1C) */

    sampleCount++;
    msg.total = sampleCount;                  /* publish atomically with the data */

    if (xQueueSendFromISR(adcQueue, &msg, &woken) != pdTRUE) {
        /* queue full: sample intentionally dropped; count it if you need to */
    }

    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg)
{
    adc_msg_t msg;
    char      buf[SPI_BUF_LEN];

    for (;;) {
        if (xQueueReceive(adcQueue, &msg, portMAX_DELAY) != pdTRUE) {
            continue;
        }

        if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
            int n = snprintf(buf, sizeof buf,
                             "ADC=%" PRIu16 " total=%" PRIu32 "\r\n",
                             msg.value, msg.total);
            if (n > 0 && (size_t)n < sizeof buf) {
                SPI_Write(buf, (size_t)n);
            }
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void)
{
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(adc_msg_t));
    spiLock  = xSemaphoreCreateMutex();
    configASSERT(adcQueue != NULL && spiLock != NULL);

    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIORITY);   /* unshifted value */
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK,
                             NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();

    /* Only reached if the idle task could not be created. */
    for (;;);
}
```

Plus, in `FreeRTOSConfig.h`:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  5   /* as library value; see Bug 1 */
#define configASSERT(x)  if (!(x)) taskDISABLE_INTERRUPTS(); for(;;);
#define configCHECK_FOR_STACK_OVERFLOW  2
#define configUSE_MALLOC_FAILED_HOOK     1
```

and set PendSV/SysTick to the lowest priority (15).

---

## If the ADC really needs priority 0

Then it cannot call FreeRTOS at all. Two workable designs:

1. **Lock-free SPSC ring buffer**: the ISR at priority 0 writes an index-protected slot; the task reads it and only uses a semaphore when it needs to hand off to another task. Safe because there is exactly one producer and one consumer and each slot is a single aligned 32-bit store.
2. **DMA in circular/double-buffer mode** with the DMA completion interrupt at a legal priority (≥ 5), or with the priority-0 DMA ISR only doing a pointer swap and setting a flag polled by the task. This removes the per-sample interrupt entirely and is the right answer for anything above a few kS/s.