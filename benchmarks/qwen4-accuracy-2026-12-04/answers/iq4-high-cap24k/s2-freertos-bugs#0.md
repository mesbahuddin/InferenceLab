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

28. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` — on Cortex-M4 with 4 priority bits implemented (values 0-15 in the top 4 bits), NVIC_SetPriority takes the value pre-shifted (i.e., 0x50). Setting `5` means priority 5 << 4 = 0x50 which is correct if the library expects the raw register value. FreeRTOS's `NVIC_SetPriority` in CMSIS takes the unshifted priority and shifts internally... Let me recall: CMSIS `NVIC_SetPriority_IRQn` for ARMv7-M: `ICSR/SCB`... Actually CMSIS's `NVIC_SetPriority` does: `temp = (__NVIC_PRIO_BITS); ULCPR = (prio << (8 - __NVIC_PRIO_BITS));` So passing 5 with 4 bits gives 0x50. So it's consistent with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 meaning the logical value 5. OK so the numeric units aren't a bug per se, but note that some codebases pass raw shifted values — flag as "check units". Actually FreeRTOS docs say configMAX_SYSCALL_INTERRUPT_PRIORITY must be set as a raw priority value... The FreeRTOS docs say: "The configMAX_SYSCALL_INTERRUPT_PRIORITY must be set ... as a raw, left-justified value" hmm. Let me recall the actual doc: In FreeRTOS-Cortex-M3/M4 docs, section "Static priorities and nested pre-emption": configMAX_SYSCALL_INTERRUPT_PRIORITY must be defined as the raw value, e.g. `#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5` — there's a note: "If the kernel is configured to allow the application to set the priority of any interrupt... " Actually there's a well-known note: "configMAX_SYSCALL_INTERRUPT_PRIORITY ... should be defined as the actual value on the core, i.e., 5 not 0x50." Hmm. I recall FreeRTOS docs: "The configMAX_SYSCALL_INTERRUPT_PRIORITY ... is compared to the raw priority, so if using a 8-bit priority with only 4 implemented bits, ..." I'll just mention that the units must match and to use `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` / verify with `vPortValidateInterruptPriority()` and `portNVIC_SYSPRI` bits, and set the priority grouping to all bits preemption (`NVIC_SetPriorityGrouping(0)` or 4-bit implementation). I'd keep this as a "verify" note rather than assert a definite bug.

Let me structure the answer:

- Critical/crash bugs (ranked).
- Concurrency bugs.
- Robustness/portability.
- Then corrected code.

Let me write the corrected code.

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>

#define ADC_SAMPLE_IRQ_PRIORITY  configMAX_SYSCALL_INTERRUPT_PRIORITY  /* 5, lowest allowed urgency for ISR API calls */
#define ADC_QUEUE_LEN            16u

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;

void ADC_IRQHandler(void)
{
    /* 1. clear the peripheral interrupt flag FIRST (device specific) */
    ADC_ClearFlag(ADC1, ADC_FLAG_EOC | ADC_FLAG_OVR);

    const uint16_t val = (uint16_t)ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* 2. last-value-wins if the queue is full; consumer must not lose the
     *    "latest" sample and the producer never blocks. */
    if (xQueueOverwrite(adcQueue, &val) != pdPASS) {
        /* only possible if the queue handle is invalid */
    }
    sampleCount++;                     /* safe: 32-bit aligned, and only ever
                                        * incremented from this ISR */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Hmm, with `xQueueOverwrite` the count of dropped samples: could count drops. Let's keep it simple: use xQueueSendFromISR and count drops on failure, or use overwrite. I'll present overwrite with a dropped counter.

Actually careful: `xQueueOverwrite` requires the queue be created... it works with any queue; docs say the queue must be created with length 1? No — "xQueueOverwrite() ... can be used on any queue... it is intended for use with queues that hold a single item." It works on multi-item queues too but semantics. I'll just use SendFromISR with drop counting, which is unambiguous.

ProcessTask:

```c
void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) {
            continue;
        }

        uint32_t n;
        taskENTER_CRITICAL();
        n = sampleCount;
        taskEXIT_CRITICAL();

        int len = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                           (unsigned)v, (unsigned long)n);
        if (len < 0 || (size_t)len >= sizeof(buf)) { /* truncation: handle */ }

        xSemaphoreTake(spiLock, portMAX_DELAY);
        SPI_Write(buf, (size_t)len);
        xSemaphoreGive(spiLock);
    }
}
```

main:

```c
int main(void)
{
    NVIC_SetPriorityGrouping(...);  /* match FreeRTOS expectation */

    spiLock  = xSemaphoreCreateMutex();          /* priority inheritance */
    configASSERT(spiLock != NULL);
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(adcQueue != NULL);

    xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);   /* check return */

    NVIC_SetPriority(ADC_IRQn, ADC_SAMPLE_IRQ_PRIORITY);
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_EnableIRQ(ADC_IRQn);   /* only once queue exists and scheduler about to start */

    vTaskStartScheduler();
    configASSERT(!"scheduler returned");
    for(;;);
}
```

Also mention: enable interrupts for ISR priority >= 5 only; if a truly hard-real-time ADC ISR is needed, either don't call FreeRTOS at all (just push into a lock-free ring buffer read by a task) or use `configMAX_SYSCALL_INTERRUPT_PRIORITY` = higher urgency.

Also mention FreeRTOSConfig requirements: `configMAX_SYSCALL_INTERRUPT_PRIORITY` defined, `configASSERT` defined, `configCHECK_FOR_STACK_OVERFLOW=2`, `configUSE_PREEMPTION`, `configPRIO_BITS` matching.

Let me also double-check bug list for anything else:

- `xQueueCreate(16, sizeof(uint32_t))` then receive into uint16_t → 2-byte stack overflow. ✔
- `xQueueSend` from ISR: not only illegal API, but with portMAX_DELAY in an ISR context the list handler... In FreeRTOS `xQueueGenericSend` calls `vTaskSuspendAll`? Actually xQueueGenericSend calls `taskENTER_CRITICAL` and if queue full and xBlockTime != 0 → `vTaskPlaceOnEventList` + `vTaskSwitchContext`?? It calls `xTaskRemoveFromEventList` etc. With block time it will try to block, list the current "task" which is the ISR's fake stack → catastrophic. Also it can return pdFALSE. Definitely crash. ✔
- Missing `portYIELD_FROM_ISR` → if ProcessTask has higher priority than the currently running task, the wake is delayed until next tick → latency. ✔
- Missing EOI/flag clear → interrupt storm. ✔
- Reading DR: on STM32, reading DR clears EOC? For ADC, EOC is cleared by software or by reading ADC_DR... On STM32F1, reading ADC_DR does clear EOC (actually EOC is cleared by reading ADC_DR? The reference: "EOC: cleared by software or by reading ADC_DR"). Anyway the OVR flag needs handling. Keep as device-specific warning.
- `sampleCount` non-volatile + race. ✔
- Priority 0 above 5. ✔ Also note that the ISR at priority 0 can preempt FreeRTOS critical sections → the BASEPRI masking only up to priority 4. ✔ (This is really the "why".)
- No priority inheritance on binary semaphore → priority inversion. ✔
- Stack size 64 words. ✔
- sprintf unbounded. ✔
- No NULL checks / no xTaskCreate return check. ✔
- `%lu` with uint32_t portability. ✔
- IRQ enabled before scheduler start; if ADC already converting, ISR runs before scheduler → crash. Also `NVIC_SetPriority` before `NVIC_EnableIRQ` order fine. ✔
- Also: enabling the interrupt with priority 0 — if FreeRTOS uses BASEPRI-based masking in `taskENTER_CRITICAL` (Cortex-M uses primask for critical sections in newer ports... Actually FreeRTOS Cortex-M port uses BASEPRI for `taskENTER_CRITICAL` (configMAX_SYSCALL... ) and primask for `taskENTER_CRITICAL_FROM_ISR`? In the M3/M4 port, `vPortEnterCritical`/`vPortExitCritical` manipulate BASEPRI (portDISABLE_INTERRUPTS sets BASEPRI to configMAX_SYSCALL_INTERRUPT_PRIORITY). So interrupts with priority numerically lower than 5 (more urgent) are NOT masked → race. ✔ Good.
- Also `vTaskStartScheduler` then infinite loop — fine.
- Also, `ProcessTask` reads `sampleCount` while the ISR increments → torn/stale value; use critical section. ✔ (part of race bug)
- The `xQueueReceive` == pdTRUE check plus portMAX_DELAY: fine.
- Potential: `buf` uninitialized if sprintf fails. minor.
- No `const`/static issues. minor.
- `SPI_Write` length type: strlen returns size_t, fine.
- Missing includes. minor.
- One more: `xSemaphoreCreateBinary()` before scheduler start leaves semaphore "empty" — correct for a lock. If it had been `xSemaphoreCreateCounting(1,1)` it'd start available and two tasks could... not relevant. But note: a binary semaphore used as a lock is fine as long as it's given after use; however if created binary and someone gives it... fine.
- Missing `vPortDefineHeapRegions` / heap size — not in scope.
- Also: `ProcessTask` doesn't check for error from SPI_Write.

Also should mention: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` but FreeRTOS requires that `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` and the number of implemented priority bits match; if only 3 bits implemented (0-7 shifted), 5 → 0x28 fine.

Also the ISR uses `xQueueSend` with portMAX_DELAY: even the "FromISR" version doesn't accept portMAX_DELAY (it has no delay parameter). ✔

One more potential bug: queue length 16 with an ISR at high rate → overflow; also if using `xQueueSend` blocking in ISR that would block. Fixed by policy.

I'll also add a summary table. Let's write it up nicely with severity ordering. Keep it thorough but organized. Include the corrected full listing at the end.

Let me count bugs to give a nice number. I'll group: A. Fatal (crash/corruption), B. Concurrency, C. Robustness/portability.

Final answer.
</thinking>

# Bug Hunt — FreeRTOS ADC/SPI Task on Cortex‑M4

I've split this into **fatal** (will corrupt memory or crash), **concurrency** (intermittent, heisenbugs), and **robustness/portability**. Line references are to the code as posted.

---

## A. Fatal bugs

### A1. ISR runs at priority 0, above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode.** On the Cortex‑M3/4 FreeRTOS port, `taskENTER_CRITICAL()` / `vPortEnterCritical()` raises **BASEPRI to `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)**. BASEPRI masks everything with a priority *number ≥ 5*; priority **0 is more urgent than 5 and is NOT masked**. So this ISR can fire in the middle of *any* kernel critical section — e.g. between the "pop the head node" and "decrement `uxMessagesWaiting`" steps of `xQueueGenericReceive` in `ProcessTask`. The result is a corrupted queue linked list, a lost/duplicated message, or `uxMessagesWaiting` going negative → hard fault or list corruption that shows up minutes later in an unrelated task. This is also exactly what `vPortValidateInterruptPriority()` / `configASSERT()` are there to catch, and what the FreeRTOS docs mean by "ISRs that call FreeRTOS API functions must have a priority number ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`".

**Fix.** Give the ADC interrupt the highest-allowed *urgency ceiling*, i.e. a priority number **≥ 5**:

```c
#define ADC_IRQ_PRIORITY  configMAX_SYSCALL_INTERRUPT_PRIORITY  /* 5 */
NVIC_SetPriority(ADC_IRQn, ADC_IRQ_PRIORITY);
```

Also make sure `configASSERT` is defined in `FreeRTOSConfig.h` (it calls `vPortValidateInterruptPriority()` for you), that `configPRIO_BITS`/`configLIBRARY_LOWEST_INTERRUPT_PRIORITY` match the implemented bits on your part, and that the priority grouping is set to all‑preemption (`NVIC_SetPriorityGrouping(0)` / 4 bits) so `5` means what you think.

> If the ADC ISR genuinely must run at priority 0 (hard real time), then it **must not touch the kernel at all**: write into a lock-free SPSC ring buffer / use `xQueueOverwriteFromISR`-free raw storage and let a task pick it up. You cannot have both "priority 0" and "calls FreeRTOS API".

---

### A2. Blocking `xQueueSend(..., portMAX_DELAY)` called from an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode.** Two separate wrong things:

1. **Wrong API.** `xQueueSend` is the *task* variant. From ISR context it will call `xTaskRemoveFromEventList`/`vTaskPlaceOnEventList` on whatever happens to be "current", i.e. the ISR's interrupted stack frame. It will list an interrupt frame as a blocked task, then possibly `vTaskSwitchContext()` off a stack it doesn't own → garbage task switching, hard fault.
2. **`portMAX_DELAY` from an ISR is meaningless** — there is nothing to block, and no one to unblock it. The API doesn't even take a block time for this reason.

It's also unbounded: if the queue ever fills it can't be satisfied, which is the point of A3.

**Fix.**

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
    droppedCount++;              /* producer must never block */
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

### A3. No `portYIELD_FROM_ISR()` — lost/deferred wake‑up

Even after switching to `xQueueSendFromISR`, forgetting the yield means that if `ProcessTask` (priority 2) has higher priority than whatever was interrupted, the context switch doesn't happen until the next SysTick. Latency becomes "up to one tick" and, worse, an ISR that unblocks a task and then runs to completion may make decisions on stale state.

**Fix.** `portYIELD_FROM_ISR(xHigherPriorityTaskWoken);` at the end of the handler (it's a no‑op when the flag is `pdFALSE`).

---

### A4. Queue item size mismatch → 2‑byte stack overflow in the receiving task

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4-byte items  */
uint16_t val = ADC1->DR;  xQueueSend(adcQueue, &val, ...);   /* sends 2 bytes */
uint16_t v;               xQueueReceive(adcQueue, &v, ...);  /* writes 4 bytes */
```

**Failure mode.** This is the nastiest one because it looks like it "works". `xQueueGenericSend` does `memcpy(&slot, pvItemToQueue, uxItemSize)` with `uxItemSize == 4`, so it reads **2 bytes past** the 2‑byte stack local `val` (uninitialized garbage — benign-looking). Then `xQueueGenericReceive` does `memcpy(&v, &slot, 4)` — writing **4 bytes into a 2‑byte object**. That clobbers 2 bytes of `ProcessTask`'s stack (adjacent locals/saved registers), giving you corruption whose symptom appears somewhere completely unrelated. It also depends on endianness, so it may silently "work" on little‑endian M4 and break on a big‑endian port.

**Fix.** Make the types agree:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```
and keep `val`/`v` as `uint16_t`. (Or, if you want to widen to 32 bits for other reasons, declare both as `uint32_t` — just don't mix.)

---

### A5. Task stack is 64 words (256 bytes) with a 64‑byte buffer and `sprintf`

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode.** `xTaskCreate`'s depth is in `StackType_t` **words**, so 64 = 256 bytes. That must hold: `buf[64]`, the `sprintf` internals (newlib's `sprintf`/`vfprintf` easily wants 100–200+ bytes and can pull in `malloc` for `%f`/float formats), plus the exception frame and any callee-saved registers. You will overflow the stack almost immediately — typically corrupting the next task's TCB/control block or the heap block header. With `heap_4` that's an exploitable/silent corruption; with a MPU or `configCHECK_FOR_STACK_OVERFLOW=2` it's an immediate (good) failure.

**Fix.**

```c
configCHECK_FOR_STACK_OVERFLOW  2   /* in FreeRTOSConfig.h */
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, &xProcTask);
configASSERT(xProcTask != NULL);
```
Then verify with `uxTaskGetStackHighWaterMark()` and right‑size. Also implement `vApplicationStackOverflowHook()`.

---

### A6. Unbounded `sprintf` into a 64‑byte buffer

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode.** Today the string is short, but the format contains two growing numbers. Once `total=` crosses ~10 digits (or you add fields), you walk off the end of `buf` into the task stack. `sprintf` has no bound; this is a latent buffer overflow waiting for the counter to grow.

**Fix.** `snprintf` with the size, and handle truncation:

```c
int len = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                   (unsigned)v, (unsigned long)n);
if (len < 0 || (size_t)len >= sizeof buf) { /* overflow: drop/flag */ }
```

---

### A7. Interrupt source flag never cleared → interrupt storm

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ...
}
```

**Failure mode.** There is no write to clear the peripheral's EOC/OVR flag (the Cortex‑M NVIC's "end of interrupt" is implicit on return, but the **peripheral's own** flag is yours to clear). If your ADC leaves EOC (or OVR on overrun) set, the ISR re-enters immediately and forever: the system is 100% inside the handler, no task ever runs, watchdog fires. OVR (overrun) is a special case — if it's set and you don't clear it, some families keep asserting.

**Fix.** Clear the source flag(s) at the top (or bottom, per the RM's recommendation) of the handler, e.g. `ADC1->SR = ~ADC_FLAG_EOC;` (STM32F1) or `CLEAR_BIT(ADC1->ISR, ADC_ISR_EOC)` (STM32F0/H7/G0). Also handle the "clear EOC by reading DR then reading DR again" sequencing your part requires.

---

### A8. Interrupt enabled before the scheduler is running / before objects are validated

```c
spiLock  = xSemaphoreCreateBinary();      /* return value not checked */
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* not checked */
NVIC_EnableIRQ(ADC_IRQn);
```

**Failure mode.** If the ADC peripheral is already converting (started in `SystemInit`/board init, DMA, continuous mode, or a pending flag from before), the ISR fires the instant `NVIC_EnableIRQ` returns — **before `vTaskStartScheduler()`**. There is no scheduler, `pxCurrentTCB` is NULL, and the API call explodes. Separately, if either allocation fails (heap exhausted) you get `NULL` handles passed to queue functions → hard fault on the first sample, with no diagnostic.

**Fix.** Check the handles (`configASSERT(adcQueue && spiLock)`), create the task and check its return, clear any pending IRQ, and enable the NVIC **last**, immediately before `vTaskStartScheduler()`. Ideally also gate on a "scheduler running" state if the hardware can raise the flag earlier.

---

## B. Concurrency bugs

### B1. `sampleCount` is shared between ISR and task with no protection

```c
static uint32_t sampleCount;   /* not volatile */
...
sampleCount++;                          /* ISR */
sprintf(buf, "... total=%lu", sampleCount);   /* task, non-atomic read */
```

**Failure mode.** `sampleCount++` is load‑modify‑store, not atomic. Because it's written from an ISR it *happens* not to race with another writer today — but:
* It's **not `volatile`**, so the compiler is free to cache it, reload it oddly, or (in the task) hoist the read; a non-`volatile` object shared with an ISR is formally undefined behaviour and in practice fragile.
* The task's read is not synchronized with the ISR's write, so the printed total can be stale by one sample — acceptable for a counter, but if you ever change this to a "consume the count" pattern (`n = c; c = 0;`) you get lost samples.
* If you ever increment it from a task too, you get genuine lost updates.

**Fix.**

```c
static volatile uint32_t sampleCount;

/* ISR: 32-bit aligned increment, single writer -> fine, but document it */

/* Task: take a consistent snapshot */
uint32_t n;
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
```
(Or make it a plain counter maintained only by the ISR and read via a `portMEMORY_BARRIER()`-separated accessor; or use an atomic ring/statistics block.)

---

### B2. Binary semaphore has no priority inheritance → priority inversion

```c
spiLock = xSemaphoreCreateBinary();
xSemaphoreTake(spiLock, portMAX_DELAY);
```

**Failure mode.** A binary semaphore is not a mutex: it has no inheritance. If a low‑priority task holds `spiLock` doing a slow SPI transaction, a medium‑priority task becomes runnable and preempts it, and a high‑priority task blocks on `spiLock` — the high task is now blocked behind the medium task indefinitely ("Mars Pathfinder"). Since SPI is a shared serial resource this is a textbook inversion, and it will look like "the SPI task randomly stalls for seconds."

**Fix.** Use `xSemaphoreCreateMutex()` (which has inheritance) — the standard "use a mutex for mutual exclusion, a semaphore for signalling" rule. If you must keep a binary semaphore, at minimum ensure no lower-priority task can hold the lock across a long operation, and consider the priority‑inheritance task variant `xSemaphoreCreateMutex()` with `configUSE_MUTEXES=1` (also make sure `configUSE_RECURSIVE_MUTEXES` and `configUSE_COUNTING_SEMAPHORES` are consistent with your config).

---

### B3. Queue overflow policy is undefined (and the ISR "blocks")

**Failure mode.** Queue depth 16 with an ADC producing samples at, say, 100 kHz while a task formats and drives SPI at maybe 10 kHz: the queue fills. With the current code the ISR blocks (crash). Even after fixing to `xQueueSendFromISR`, samples are silently dropped with no record, so you can't tell whether your consumer is keeping up or your telemetry is lying.

**Fix.** Pick an explicit policy:
* **Last‑value‑wins** (typical for a control loop): use `xQueueOverwrite()` from the ISR (queue can even be length 1) so the consumer always sees the newest sample; count the overwrites.
* **No loss**: size the queue for worst‑case producer/consumer burst mismatch, and count/flag drops so you can detect it.

```c
if (xQueueSendFromISR(adcQueue, &val, &xWoken) != pdPASS) {
    droppedCount++;   /* also volatile, ISR-only writer */
}
```

---

### B4. Lock can leak on error paths / if `SPI_Write` can fail or block oddly

**Failure mode.** If `SPI_Write` ever returns early on error (or you later add an `if` between take and give), `spiLock` is never given → permanent deadlock of every SPI user. Also, if `SPI_Write` busy‑waits inside a `taskENTER_CRITICAL()`, it disables interrupts for the whole transaction and destroys your system's responsiveness; and if `SPI_Write` is interrupt‑driven and returns immediately, the semaphore isn't actually protecting anything until the transfer completes.

**Fix.** Structure it so the give is unconditional (single exit point, or a `goto unlock` / cleanup block), and confirm `SPI_Write` **blocks** (uses a task‑level semaphore/completion flag with `portMAX_DELAY`, never `taskENTER_CRITICAL`) so preemption is preserved. Never call the FreeRTOS task API from inside it.

---

## C. Robustness / portability / hygiene

| # | Bug | Failure mode | Fix |
|---|-----|--------------|-----|
| C1 | `for(;;);` after `vTaskStartScheduler()` with no assert | If the scheduler returns (no idle task TCB / heap failure), you get a silent infinite loop that looks like a hang | `configASSERT(!"Scheduler returned — check heap");` then loop |
| C2 | `%lu` for `uint32_t` | Fine on arm-none-eabi (ILP32 where `uint32_t == unsigned long`) but breaks on e.g. a 64‑bit host build/test harness → varargs UB, garbage output | Use `PRIu32` from `<inttypes.h>`, or cast to `(unsigned long)`/`(unsigned)` explicitly |
| C3 | Missing includes | `strlen`, `sprintf` implicitly declared (C89) → UB / link errors; `ADC1`, `NVIC_*` need device header | `#include <stdio.h> <string.h> <inttypes.h> "FreeRTOS.h" "task.h" "queue.h" "semphr.h"` + device header |
| C4 | `xTaskCreate` return value ignored | Task never created if heap is short; system "runs" with no producer of SPI output | Check `== pdPASS`, `configASSERT` |
| C5 | `configCHECK_FOR_STACK_OVERFLOW`, `configUSE_PREEMPTION`, `configASSERT`, `configPRIO_BITS` not shown | A5/A1 go undetected | Set `configCHECK_FOR_STACK_OVERFLOW 2`, define `configASSERT`, implement `vApplicationStackOverflowHook` / `vApplicationMallocFailedHook` |
| C6 | `buf` read even if formatting fails; `SPI_Write(buf, strlen(buf))` recomputes length | Wasted cycles; possible send of uninitialized data | Use the `snprintf` return value as the length (and don't send NUL) |
| C7 | `ProcessTask` priority 2 vs. everything else unspecified | If anything higher-priority spins, the queue drains late and overruns (feeds B3) | Audit the priority map; the consumer of a high-rate ISR should be high priority |
| C8 | `sampleCount` used as "total" but only incremented when a send succeeds/fails | Reported total is a lie under overflow | Count sent and dropped separately |

---

## Corrected version

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>
#include <inttypes.h>

#define ADC_IRQ_PRIORITY   configMAX_SYSCALL_INTERRUPT_PRIORITY /* 5 = allowed */
#define ADC_QUEUE_LEN      16u
#define PROC_TASK_STACK    512u                                  /* words */

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;                 /* mutex: inheritance */
static volatile uint32_t  sampleCount;             /* ISR-only writer */
static volatile uint32_t  droppedCount;            /* ISR-only writer */

/*---------------- ISR ----------------*/
void ADC_IRQHandler(void)
{
    /* 1) clear the source first, or we storm (A7) */
    ADC_ClearFlag(ADC1, ADC_FLAG_EOC | ADC_FLAG_OVR);   /* device specific */

    const uint16_t val = (uint16_t)ADC1->DR;           /* A4: uint16_t */

    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* 2) FromISR API, never block; explicit overflow policy (A2, B3) */
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
        droppedCount++;
    }
    sampleCount++;                /* 32-bit aligned, single writer */

    /* 3) yield if we unblocked something more urgent (A3) */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

/*---------------- consumer ----------------*/
void ProcessTask(void *arg)
{
    (void)arg;
    uint16_t v;                 /* A4: matches queue item size */
    char     buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) {
            continue;
        }

        uint32_t n;
        taskENTER_CRITICAL();   /* consistent snapshot (B1) */
        n = sampleCount;
        taskEXIT_CRITICAL();

        int len = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n",
                           (unsigned)v, n);          /* A6, C2, C6 */
        if (len < 0 || (size_t)len >= sizeof buf) {
            continue;               /* truncation: drop rather than corrupt */
        }

        if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {  /* B2 */
            SPI_Write(buf, (size_t)len);
            xSemaphoreGive(spiLock);   /* unconditional give (B4) */
        }
    }
}

/*---------------- init ----------------*/
int main(void)
{
    Board_Init();               /* do NOT leave the ADC IRQ source live yet */

    NVIC_SetPriorityGrouping(0);            /* match FreeRTOS expectation (A1) */

    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(spiLock  != NULL);
    configASSERT(adcQueue != NULL);

    TaskHandle_t xProc = NULL;
    configASSERT(xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK,
                             NULL, 2, &xProc) == pdPASS);

    /* start the peripheral only now: queue exists, scheduler about to run */
    ADC_StartConversions();
    NVIC_ClearPendingIRQ(ADC_IRQn);
    NVIC_SetPriority(ADC_IRQn, ADC_IRQ_PRIORITY);   /* A1: >= 5 */
    NVIC_EnableIRQ(ADC_IRQn);

    vTaskStartScheduler();

    configASSERT(!"vTaskStartScheduler() returned - heap exhaustion?");
    for (;;) { }
}

void vApplicationStackOverflowHook(TaskHandle_t t, char *n)
{ (void)t; (void)n; configASSERT(!"stack overflow"); for(;;){} }

void vApplicationMallocFailedHook(void) { configASSERT(!"OOM"); for(;;){} }
```

---

## The two rules this code breaks most expensively

1. **Priority discipline:** an interrupt may only call a FreeRTOS function if its NVIC priority number is `>= configMAX_SYSCALL_INTERRUPT_PRIORITY`. `0 < 5` means the ISR is invisible to `taskENTER_CRITICAL()` and will corrupt the kernel's data structures mid-update.
2. **ISR ≠ task API:** in an ISR use the `...FromISR` variants, never a block time, always pass `&xHigherPriorityTaskWoken`, and always end with `portYIELD_FROM_ISR()`.

And the silent killer: **`xQueueCreate(n, sizeof(uint32_t))` + `xQueueReceive(&uint16)`** is a 2‑byte stack overflow that compiles, links, and "works" until it doesn't.