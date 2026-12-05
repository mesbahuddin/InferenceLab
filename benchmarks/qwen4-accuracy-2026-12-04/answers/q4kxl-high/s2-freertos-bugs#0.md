<thinking>
The user wants a thorough bug review of FreeRTOS code on Cortex-M4 with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5. Let me enumerate bugs.

1. **xQueueSend with portMAX_DELAY from an ISR** — must use `xQueueSendFromISR` / `xQueueSendToBackFromISR` with `pxHigherPriorityTaskWoken` and `portYIELD_FROM_ISR()`. Also `portMAX_DELAY` is not allowed from ISR — no timeout allowed in ISRs; must use 0. Failure mode: the ISR calls a function that may block / uses tick-less path incorrectly, could assert or corrupt; on some ports portMAX_DELAY in ISR asserts. Fix: use FromISR variant with NULL woken param and check.

2. **NVIC priority 0 is above (more urgent than) configMAX_SYSCALL_INTERRUPT_PRIORITY = 5** — priority 0 is *higher* priority than the max syscall priority, so FreeRTOS API calls from that ISR are illegal. Any interrupt that calls FreeRTOS API must have priority numerically >= 5 (i.e., lower or equal urgency). Failure mode: memory corruption / race on critical sections because the kernel's critical sections (BASEPRI masking to priority 5) cannot mask this ISR; scheduler data structures corrupted; interrupt can preempt critical section. Fix: `NVIC_SetPriority(ADC_IRQn, 5)` (or any value ≥ 5, e.g., 5..15).

Also need to set NVIC priority group so that all bits implement preemption priority (no subpriority), e.g., `NVIC_PriorityGroup_4` on STM32 SPL / `__NVIC_PRIO_BITS` handling. Also on Cortex-M4 with FreeRTOS, need to make sure the priority bits implemented (e.g., 4 bits → priorities 0..15).

3. **Queue size mismatch / type mismatch**: `xQueueCreate(16, sizeof(uint32_t))` = 4 bytes per item but ISR pushes a `uint16_t` (2 bytes) and ProcessTask receives into `uint16_t v`. Queue item size must match the size of the object being sent/received. Failure: xQueueSend copies 4 bytes from a 2-byte stack variable → reads uninitialized stack bytes (and possible stack over-read); receive copies 4 bytes into a 2-byte object → buffer overflow of 2 bytes on ProcessTask's stack, corrupting `buf` or saved registers. Fix: create queue with `sizeof(uint16_t)`.

4. **Stack size of ProcessTask = 64 words** — Cortex-M port uses words. With FreeConfigMINIMAL_STACK_SIZE etc. `sprintf` needs a few hundred bytes; plus buf[64] on stack. 64 words = 256 bytes — likely overflow, and stack overflow detection may not catch reliably. Fix: increase to e.g. configMINIMAL_STACK_SIZE*4 or compute; also remove sprintf from a task if not needed, or use snprintf. Also consider that the ISR uses stack (not the task stack, so fine).

5. **sprintf not bounds-checked** — buf[64] with "ADC=%u total=%lu\r\n" — value lengths could exceed; use snprintf. Also `%lu` with uint32_t — on this platform unsigned long is 32-bit so OK-ish, but better to use PRIu32 or cast. Actually on ARM Cortex-M EABI, `unsigned long` is 32 bits, `int` is 32 bits, so uint32_t == unsigned long is fine. But it's still a portability nit. Also note the float-free variant needed... not a bug per se. Mention `snprintf(buf, sizeof buf, ...)`.

6. **`sampleCount++` in ISR read by task without critical section / volatile** — race and no volatile: compiler may cache; non-atomic read-modify-write... Actually the task only reads, ISR writes. Read of a uint32_t is atomic on Cortex-M4 for aligned access. But the compiler may hoist/optimize since it's not volatile. Also, the ISR can fire between queue send and read — minor. The real bug: missing `volatile` → the task may read a stale value; also if the task ever increments it, race. Add `volatile` and guard with taskENTER_CRITICAL if it needs atomicity. Also note reading it after xQueueReceive: the increment happens after the send, so the printed count may lag by one. Minor ordering issue.

7. **Missing error checking on xSemaphoreCreateBinary/xQueueCreate returning NULL** — if heap exhausted, NULL handles are passed → NULL dereference in ISR and task. Also should use xQueueCreateStatic / heap_4 config. Fix: check for NULL.

8. **Binary semaphore used as mutex without priority inheritance** — binary semaphore can cause priority inversion and no inheritance; use `xSemaphoreCreateMutex()`. Also a mutex should not be taken from ISR (they take it in a task here, fine). Failure mode: priority inversion, unbounded blocking.

9. **`SPI_Write` called while... ** Hmm, is SPI_Write blocking? If it blocks internally using non-FromISR APIs fine. If it uses busy-wait that's a design issue. Also potential issue: the ISR-driven queue and the task holding the SPI lock — not a bug. But if SPI_Write is an ISR-safe DMA-based function... unspecified. Could mention: if SPI_Write internally uses queue/semaphore with block time, must be called from a task (it is). Fine.

10. **ISR priority vs. priority inheritance / also the queue's mutex?** Queues have no mutex. OK.

11. **No `configASSERT` defined / `INCLUDE_...`** — minor.

12. **Missing `vPortDefineHeapRegions`/heap config** — not shown.

13. **`vTaskStartScheduler()` return check**: they do `for(;;)` after — okay but should also disable interrupts? Standard idiom is fine. Could mention that main should have interrupts disabled or use taskDISABLE... Actually the standard is fine.

14. **ADC IRQ handler doesn't clear the interrupt flag / doesn't handle overrun or spurious interrupts** — reads DR but never clears EOC flag, never checks DRDY, so it may re-enter forever or miss. Also no check that the interrupt is from the right source (multiple flags). Failure: infinite interrupt storm starving the task, or reading stale data. Fix: check/clear flags, handle OVR.

15. **Reading `ADC1->DR` may not be the right thing on STM32F4** (needs `ADC_DR` and clear flag). Also on some MCUs reading DR clears flag. Fine to mention as a hardware-level concern.

16. **Queue overflow handling**: with portMAX_DELAY in ISR (illegal) — but also if the queue fills up (task too slow / SPI slow), samples are lost. Should handle the failure to send and count drops. Fix: use FromISR with 0 delay and check return.

17. **`ProcessTask` never yields otherwise; priority 2 with blocking — fine.** But `xTaskCreate` return value unchecked (pxCreatedTask is fine, but return must be checked for pdPASS).

18. **`sampleCount` printed with `%lu` but declared `uint32_t`** — as noted. Also `total=` semantics: it counts interrupts, not necessarily processed samples.

19. **Task stack also needs to accommodate sprintf's internal usage and possibly the newlib stack usage; also `strlen(buf)` after sprintf — if sprintf overflowed, strlen reads out of bounds.**

20. **Missing `volatile`/atomic for handles?** Handles are written before scheduler start, fine.

21. **The ISR calls `xQueueSend` before incrementing sampleCount — but the higher-priority yield: if ProcessTask has higher priority, need portYIELD_FROM_ISR. ProcessTask priority 2 is lower than... task priorities: ProcessTask=2. If any higher priority task waits on queue, must yield. Even if not needed here, correct practice: capture xHigherPriorityTaskWoken and call portYIELD_FROM_ISR(). Fix included.

22. **On Cortex-M, `NVIC_SetPriority(ADC_IRQn, 0)` with configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY not used** — recommend using the macro `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` to convert.

23. **Critical-section / BASEPRI: also FreeRTOS requires that any ISR that uses FreeRTOS API be at or below max syscall priority; additionally, ISRs at priority 0-4 must not call any API. Also `taskENTER_CRITICAL` masks only up to 5, so a priority-0 ISR can corrupt. Covered in #2.**

24. **Buffer `buf` is on task stack; if `SPI_Write` is asynchronous/DMA and returns before transmission completes, `buf` may be modified/overwritten before the DMA finishes** — a classic bug: passing a stack buffer to a DMA/async write. Mention as a possible bug depending on SPI_Write semantics. Good catch to mention.

25. **`main` should not return / no default handler; also missing `INT_X` stuff — skip.**

26. **Missing `configCHECK_FOR_STACK_OVERFLOW` and idle hook — recommendation.**

27. Also: **the ISR increments sampleCount with `++` — if this variable is also modified elsewhere... not here. But it's read in ProcessTask without disabling interrupts → torn read? No, aligned 32-bit read atomic.** So mainly volatile.

28. **Potential issue: reading `ADC1->DR` in the ISR when the interrupt could be triggered by other sources (e.g., overrun) → spurious.**

29. **Queue created with 16 items; but `sizeof(uint32_t)` — also the queue is not created with static allocation; heap_4 needs `configSUPPORT_DYNAMIC_ALLOCATION`.**

30. **xQueueReceive returning pdTRUE check inside if — fine but redundant; if queue empty, blocks forever.**

Let me also consider: `xSemaphoreTake(spiLock, portMAX_DELAY)` on a binary semaphore created with `xSemaphoreCreateBinary` — initially empty ("given" state 0), so the first take blocks forever unless someone gives it! That's a real bug: `xSemaphoreCreateBinary()` creates a semaphore in the *not-available* state; you must call `xSemaphoreGive()` before first use. This is a genuine deadlock bug. Great catch. Fix: give it once at init, or use `xSemaphoreCreateMutex()` (which starts available).

That's a strong bug. Also using binary semaphore as mutex → no priority inheritance → priority inversion; use mutex.

Let me organize the answer: Critical bugs (will corrupt/fail), then moderate, then style/robustness. Provide fixed code.

Also mention: `portMAX_DELAY` in ISR — on many FreeRTOS ports `configASSERT` catches `xTicksToWait != 0` in FromISR variants. In the standard (non-FromISR) API from ISR, `xQueueSend` will call `xQueueGenericSend` which may call `vTaskPlaceOnEventList` and `portYIELD`... Actually the failure mode: it can block the ISR context forever (deadlock), and it will corrupt scheduler state because it's called with interrupts... hmm. Also `xQueueSend` may end up calling `vTaskSuspend`/`prvAddCurrentTaskToDelayedList` with the ISR's "current task" (which is whatever task was interrupted) → the interrupted task gets put into the blocked state while it's still running → catastrophic. Good explanation.

Also mention: `portYIELD` from within an ISR without PendSV: `portYIELD` sets PendSV pending, which won't run until the ISR returns, but the kernel state may be corrupted because the interrupted task was placed on a delay list; and `xQueueSend` isn't in the ISR-safe API set. Also on Cortex-M ports, `xQueueSend` calls `taskENTER_CRITICAL` which uses BASEPRI... fine.

Also mention the ordering: increment sampleCount before or after sending — and make it volatile, and consider that the printed value may be inconsistent.

Another: The ISR priority 0 also means it can preempt FreeRTOS's critical sections and the SVC/PendSV? SVC priority is usually set to... FreeRTOS sets PendSV and SVC to lowest priority (configMAX_SYSCALL... actually they're set to the lowest, i.e. 15 or 0xff). Priority 0 ADC ISR preempting PendSV is fine, but combined with API calls it's the problem.

Additionally: the NVIC priority grouping must ensure that the "priority" set is a preempt priority with 0 subpriority bits, otherwise priority 5 vs 0 semantics differ. On STM32 with 4 priority bits, `NVIC_PriorityGroup_4` (all preempt). Mention.

Also, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` but the value passed to NVIC_SetPriority must be scaled: `NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY << (8 - configPRIO_BITS))`. Good detail.

Also mention: task priority 2 — must be < configMAX_PRIORITIES. fine.

Let me also flag: `char buf[64]` + `sprintf` with `%lu` — newlib-nano `sprintf` with `%lu` needs no float; fine. But `sprintf` into a stack buffer with unbounded output → use snprintf.

Also: `strlen(buf)` recomputes; better to have sprintf return length.

Also potential bug: no `#include`s, `SPI_Write` return value unchecked.

Also: reading the ADC value as uint16_t then queue item 4 bytes — covered.

Another consideration: **ProcessTask has priority 2 and blocks on the SPI lock and queue; if SPI_Write is slow, queue overflows → data loss.** Recommend handling send failure and counting drops.

One more: `xTaskCreate` with stack depth 64 — on Cortex-M the depth is in words (4 bytes) = 256 bytes; plus the TCB. sprintf typically uses 100+ bytes; buf 64 bytes; total likely overflow. Also FreeRTOS's `configCHECK_FOR_STACK_OVERFLOW` method 1/2. Fix: 256+ words or measure with uxTaskGetStackHighWaterMark.

Also: main's stack — vTaskStartScheduler doesn't use main's stack in the M3/M4 port (uses its own), fine.

Let me also note the missing `volatile` on handles is unnecessary but `sampleCount` needs volatile.

Also: `static uint32_t sampleCount;` shared between ISR and task — if you ever print it, use a critical section for consistent snapshot. Provide fix: read inside taskENTER_CRITICAL/taskEXIT_CRITICAL, or make it a per-ISR counter and use atomic.

I should also mention there's no `ADC` flag clearing → the ISR will fire repeatedly.

Also mention: no watchdog / no idle hook, but not bugs.

Let me write the answer with a numbered list: Bug, failure mode, fix. Then give corrected code.

I'll order by severity.

Let me write the corrected code carefully.

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"

static QueueHandle_t  adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

#define ADC_QUEUE_LEN   16
#define ADC_ISR_PRIORITY  5u   /* == configMAX_SYSCALL_INTERRUPT_PRIORITY */

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t woken = pdFALSE;

    if (ADC1->SR & ADC_SR_OVR) {          /* overrun: discard, clear */
        ADC1->SR = ~ADC_SR_OVR;
    }
    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;         /* reading DR clears EOC on F4 */
        sampleCount++;
        if (xQueueSendToBackFromISR(adcQueue, &val, &woken) != pdPASS) {
            droppedCount++;
        }
    }
    portYIELD_FROM_ISR(woken);
}
```

Note `portYIELD_FROM_ISR(x)` with x==pdFALSE is a no-op macro — fine.

ProcessTask:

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

            int n = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                             (unsigned)v, (unsigned long)total);
            if (n > 0) {
                if ((unsigned)n < sizeof buf) {
                    xSemaphoreTake(spiLock, portMAX_DELAY);
                    SPI_Write(buf, (unsigned)n);
                    xSemaphoreGive(spiLock);
                }
            }
        }
    }
}
```

Hmm, taskENTER_CRITICAL masks interrupts up to configMAX_SYSCALL — the read of a 32-bit volatile is already atomic, but for consistency. Fine.

main:

```c
int main(void)
{
    hw_init();  /* clocks, ADC, SPI, NVIC grouping */

    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(adcQueue != NULL);
    spiLock = xSemaphoreCreateMutex();
    configASSERT(spiLock != NULL);

    NVIC_SetPriorityGrouping(NVIC_PRIOGROUP_ALL_PREEMPT); /* e.g. 4 on F4 */
    NVIC_SetPriority(ADC_IRQn, ADC_ISR_PRIORITY << (8u - configPRIO_BITS));
    NVIC_EnableIRQ(ADC_IRQn);   /* only safe once the ISR uses FromISR APIs at prio >= 5 */

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();
    configASSERT(NULL);   /* should never get here */
    for (;;);
}
```

Careful: enabling the ADC IRQ before the scheduler starts is fine as long as the ISR uses FromISR APIs at legal priority. But the queue must exist. Yes. Actually better: enable the interrupt after the scheduler starts, or at least after handles created. It's fine.

Note NVIC_SetPriorityGrouping is STM32 SPL; for CMSIS use `NVIC_SetPriorityGrouping(0)` in CMSIS 5 (which is 4 bits preempt). Mention that the exact API depends on the library.

I'll also note the `portYIELD_FROM_ISR` needs `#include "task.h"` and that `portMAX_DELAY` must not be used in ISR.

Also mention: If ADC IRQ priority must be 0 (e.g., for hard real-time), then you must not call any FreeRTOS API from it — instead just push into a lock-free SPSC ring buffer and let a task process it.

Let me count the bugs and make a nice list. I'll group into "Fatal", "Serious", "Robustness/style".

Bug list:

1. FreeRTOS API called from ISR (`xQueueSend` instead of `xQueueSendFromISR`).
2. `portMAX_DELAY` timeout from ISR — illegal (no blocking in ISR).
3. No `pxHigherPriorityTaskWoken` / `portYIELD_FROM_ISR` — missed yield.
4. NVIC priority 0 > max syscall priority 5 → illegal to call API from that ISR; also cannot be masked by critical sections. Need to fix priority to ≥5 and set priority grouping / scaling.
5. Queue item size mismatch (sizeof(uint32_t) vs uint16_t) → 2-byte stack buffer overflow in ProcessTask + garbage in queue.
6. Binary semaphore never given → first take blocks forever (deadlock). Plus binary semaphore as mutex: no priority inheritance → use mutex.
7. `sprintf` unbounded into `buf[64]` → overflow; `strlen` after. Use snprintf and use return value.
8. Task stack 64 words too small for sprintf + buf → stack overflow.
9. `sampleCount` not volatile; shared ISR/task without protection; also incremented after the send so the reported total can lag.
10. No NULL checks on handle creation, no check of xTaskCreate return.
11. ISR never clears/handles interrupt flags or overrun → interrupt storm / stale reads / missed samples.
12. Queue overflow not handled → silent data loss (and if it were a blocking send from ISR, deadlock).
13. `SPI_Write` return ignored; if it's asynchronous/DMA and `buf` is a stack local, the buffer can be reused/overwritten before the transfer completes (lifetime bug).
14. `configASSERT` not enabled — these bugs would be silently caught.
15. Possibly: `%lu`/uint32_t format mismatch (minor, but note PRIu32).
16. Also missing: no way for ProcessTask to be woken for shutdown; minor.

Also could mention: `xQueueReceive` check `== pdTRUE` inside if is fine.

Also: potential issue that `ProcessTask` priority 2 and it's the only task; if it blocks on SPI lock while an idle... fine.

Another one: the code calls `NVIC_SetPriority(ADC_IRQn, 0)` — 0 is the *highest* priority; FreeRTOS's configMAX_SYSCALL_INTERRUPT_PRIORITY=5 means ISRs at 0..4 must not call API. Also, FreeRTOS requires `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` to be converted. I've covered.

One more subtle one: on Cortex-M4 with FreeRTOS, if you set an ISR priority to 0 and also use `taskENTER_CRITICAL`, the BASEPRI mask (to 5) won't block it — already covered.

Also: should the ADC ISR be higher priority than the SPI ISR? Not relevant.

Another possible bug: `xSemaphoreCreateBinary` before scheduler start is fine.

I might also mention that `main`'s `for(;;)` should have interrupts masked or a watchdog, minor.

Also, one more: no `ADC` init/`RCC` shown — out of scope.

I'll write it up now. Use headers and code blocks. Keep it tight but complete. Include a "corrected code" section at the end.

Severity ordering; number them.

Let me make sure about `xQueueSendToBackFromISR` and `portMAX_DELAY`: FreeRTOS asserts `configASSERT(pxQueue != NULL)` and in xQueueGenericSendFromISR there's `configASSERT(xTicksToWait == 0)`? Actually the FromISR functions don't take a timeout at all — the signature has no xTicksToWait. So the "portMAX_DELAY in ISR" bug is really "using the blocking API from an ISR". But there is a related thing: `xQueueSendFromISR` doesn't accept a timeout, so you can't even express it. I'll frame bug 2 as: the blocking API's portMAX_DELAY means the ISR will deadlock/corrupt state; there's no timeout in the ISR API — you must use 0/FromISR. And also note that queue-full must be handled explicitly. I'll merge 1 and 2 but keep them distinct enough. Actually let me keep them as separate items since the user asked for "every bug" — but I'll note they're related. I'll present as #1 (wrong API) and #2 (no full-queue policy) to be accurate. Hmm, better: 

Bug 1: `xQueueSend` from ISR (should be FromISR variant).
Bug 2: `portMAX_DELAY` blocking timeout from ISR — illegal; plus no overflow policy.
Bug 3: no yield.

Fine. Let's write.

For the stack depth: FreeRTOS Cortex-M `usStackDepth` is in StackType_t = uint32_t words. 64 words = 256 bytes. ProcessTask frame: buf[64] = 64 bytes, plus sprintf internals (newlib nano vfprintf can use 100-200 bytes even without floats), plus SPI_Write frame. Very likely overflow. Recommend ≥ 256 words (1 KB) or measure with uxTaskGetStackHighWaterMark.

Also worth noting: with `configCHECK_FOR_STACK_OVERFLOW` enabled and a hook, you'd catch it.

Now write.
</thinking>

# Bug hunt — FreeRTOS ADC → SPI sample logger

I've grouped these by severity. Every item lists the failure mode first, then the fix.

---

## FATAL — will corrupt memory or hang

### 1. FreeRTOS API called from an ISR: `xQueueSend()` instead of `xQueueSendFromISR()`

**Failure mode.** `xQueueSend()` is the *blocking* API. Called from ISR context it will:
- call `vTaskPlaceOnEventList()` / `prvAddCurrentTaskToDelayedList()` on whatever task happened to be interrupted — that task gets marked **Blocked** while it is still the running task;
- if the queue is full, the "current task" is suspended forever → the ISR never returns, the system deadlocks;
- call `portYIELD()`/`taskEXIT_CRITICAL()` paths that assume task context, corrupting the ready lists.

Symptom is usually random corruption in `pxReadyTasksLists` or a hard hang the first time the queue fills.

**Fix.** Always use the `...FromISR()` variants from interrupt context.

---

### 2. `portMAX_DELAY` as the timeout from an ISR

**Failure mode.** Blocking is meaningless inside an ISR — there is no scheduler to block *for*. (This is the same root cause as #1, but worth calling out: the ISR API has **no** timeout parameter at all, precisely because it must never block.)

**Fix.** Use `xQueueSendFromISR(...)` and define an explicit policy for "queue full".

---

### 3. No overflow policy — samples silently lost

**Failure mode.** Queue depth 16, producer at ADC rate, consumer gated behind an SPI transfer that is almost certainly slower than the sample rate. Once full, samples vanish with no counter and no diagnostic.

**Fix.** Check the return value of the `FromISR` send and count drops.

---

### 4. `ADC_IRQn` priority 0 violates `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

**Failure mode.** On Cortex-M, *numerically lower = more urgent*. FreeRTOS critical sections only raise BASEPRI to 5, so an ISR at priority 0 **cannot be masked**. It can preempt `xQueueSendFromISR()` / `taskENTER_CRITICAL()` mid-update and rip the kernel's linked lists apart. The rule is: any ISR that calls a FreeRTOS API must have a priority **numerically ≥ 5** (i.e. 5…15 here).

Secondary problems in the same line:
- the value passed to `NVIC_SetPriority()` must be scaled to the implemented priority bits (`configPRIO_BITS`, usually 4) — passing raw `5` on a device where the register is top-aligned is wrong;
- the **priority grouping** must give all bits to preemption priority, otherwise "5" means something different than you think;
- FreeRTOS ships `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` exactly so you don't hand-code the magic number.

**Fix.**

```c
NVIC_SetPriorityGrouping(NVIC_PRIOGROUP_ALL_PREEMPT);          /* 4 on STM32 SPL, 0 in CMSIS 5 */
NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```
If the ADC ISR genuinely *must* run at priority 0 (hard real-time), then it is **forbidden to touch any FreeRTOS object from it**: write into a lock-free single-producer/single-consumer ring buffer instead, and let a task drain it.

---

### 5. Queue item size ≠ the object being sent/received

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4-byte items  */
uint16_t val;  xQueueSend(adcQueue, &val, ...);  /* sends a 2-byte object */
uint16_t v;    xQueueReceive(adcQueue, &v, ...);
```

**Failure mode.** Two independent corruptions:
- **Over-read**: `xQueueSend` copies 4 bytes from a 2-byte stack slot → 2 bytes of garbage land in the queue (harmless data-wise, but it means you're reading uninitialised stack).
- **Buffer overflow**: `xQueueReceive` copies 4 bytes into `uint16_t v` → **2 bytes written past `v` on ProcessTask's stack**, smashing whatever the compiler placed there (often a saved register or `buf`). This is the classic "works, then randomly crashes" bug.

**Fix.** `xQueueCreate(16, sizeof(uint16_t))`, and let the compiler enforce it with `configASSERT`-style sizing or a `typedef`.

---

### 6. `xSemaphoreCreateBinary()` starts **not available** → guaranteed deadlock on first use

**Failure mode.** Unlike a mutex, a binary semaphore created with `xSemaphoreCreateBinary()` is in the *empty* state. Nobody ever calls `xSemaphoreGive(spiLock)` before `ProcessTask` does `xSemaphoreTake(spiLock, portMAX_DELAY)` → the task blocks forever on the very first sample. The system boots, receives one sample, and then does nothing.

**Fix.** Either `xSemaphoreGive(spiLock)` once during init, or (better) use a mutex — see #7.

---

### 7. Binary semaphore used as a mutual-exclusion lock → priority inversion

**Failure mode.** A mutex has priority inheritance; a binary semaphore does not. If a high-priority task ever takes `spiLock` while a low-priority task holds it, the low-priority task runs at its own priority behind all medium-priority work → unbounded, "random-looking" latency on the SPI bus. Also note: mutexes must **never** be taken from an ISR (this code doesn't, but the fix must not regress that).

**Fix.** `spiLock = xSemaphoreCreateMutex();` (also solves #6 — a mutex starts available).

---

### 8. `sprintf()` into `char buf[64]` with no bound

**Failure mode.** Unbounded write. `"ADC=%u total=%lu\r\n"` fits today, but the moment someone adds a field or the counter widens the output, you smash the stack. Worse, `strlen(buf)` afterwards relies on the NUL that the overflow just destroyed → out-of-bounds read and a bogus `SPI_Write` length.

**Fix.** `snprintf()` and use its return value instead of a second pass with `strlen()`.

---

### 9. `ProcessTask` stack depth of 64 words is far too small

**Failure mode.** On the Cortex-M port `usStackDepth` is in `StackType_t` **words**, so 64 = 256 bytes. That must hold: the `buf[64]` array, `ProcessTask`'s frame, `snprintf`/`vfprintf` internals (newlib-nano easily eats 100–200 B even without `%f`), `xQueueReceive`, `SPI_Write` and any ISR-frame spill. Result: stack overflow → corrupted TCB/next task's frame, and on many boards the overflow is detected long after the damage.

**Fix.** Use `configMINIMAL_STACK_SIZE * 2` at minimum; realistically 192–256 words. Turn on `configCHECK_FOR_STACK_OVERFLOW = 2`, add a `vApplicationStackOverflowHook()`, and verify with `uxTaskGetStackHighWaterMark()`.

---

### 10. No NULL / return-value checking on object creation

**Failure mode.** If the heap is exhausted, `xQueueCreate`/`xSemaphoreCreateMutex` return `NULL`, which is then handed to `xQueueSendFromISR` in an ISR → hard fault inside the ADC handler with a confusing stack trace, or a silent NULL-handle path in the task. Same for `xTaskCreate`'s `pdPASS`.

**Fix.** `configASSERT(handle != NULL)` at init, and check `xTaskCreate(...) == pdPASS`. (Use static allocation — `xQueueCreateStatic`/`xSemaphoreCreateMutexStatic` — if you don't want a heap failure mode at all.)

---

## SERIOUS — wrong behaviour, no crash

### 11. Missing `portYIELD_FROM_ISR()`

**Failure mode.** `...FromISR()` only *sets* a pending PendSV via the `pxHigherPriorityTaskWoken` out-param; it never yields. If the queue's only waiter is a task with priority higher than the interrupted one, the new sample is not consumed until the next tick or the next blocking event → added latency, and (with a slow SPI) a full queue.

**Fix.**

```c
BaseType_t woken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &woken);
...
portYIELD_FROM_ISR(woken);
```

### 12. `sampleCount` is not `volatile` and is read without protection

**Failure mode.** No `volatile` means the compiler is free to hoist/cache the load in `ProcessTask` (and it's a file-scope static that *is* written in another translation-visible function, so optimisation is likely). You'll see the "total" freeze or update at odd times. Separately, the counter is incremented **after** the queue send, so the value the task prints can be stale by one sample — a logic bug, not just a memory-model nit.

**Fix.** `static volatile uint32_t sampleCount;`, increment it *before* publishing the sample, and take a consistent snapshot under `taskENTER_CRITICAL()`/`taskEXIT_CRITICAL()` if you print more than one shared counter.

### 13. The ISR never clears the interrupt source / handles overrun

**Failure mode.** Reading `ADC1->DR` doesn't necessarily clear every flag (EOC/OVR depend on the peripheral). If a flag stays set, or an OVR occurs, the handler re-enters forever → an **interrupt storm** that starves every task (this is the #1 cause of "FreeRTOS stopped working after I added an ISR"). A spurious entry also reads a stale/undefined `DR` and injects a phantom sample.

**Fix.** Check the source flag, clear it, and explicitly service/clear overrun. Guard against spurious entry.

### 14. `SPI_Write()` return value ignored; possible buffer-lifetime bug

**Failure mode.** If `SPI_Write` is synchronous and blocking, ignoring its error code means silent data loss on bus failure. If it is **asynchronous/DMA** and returns as soon as the transfer is *started*, then `buf` — a stack local that is rewritten on the next loop iteration — will be transmitted while being modified → corrupted output and possibly a fault if the frame is popped. (A 64-word stack and a DMA buffer are a very bad combination.)

**Fix.** Check the return code. If the transfer is async, either wait for completion before reusing `buf`, or use a dedicated static TX buffer/ring.

### 15. `configASSERT` not enabled

**Failure mode.** This is the meta-bug. FreeRTOS's `configASSERT()` in `xQueueGenericSendFromISR`, `vTaskSwitchContext`, the queue-registry code, and the Cortex-M port's "ISR priority must be ≥ configMAX_SYSCALL_INTERRUPT_PRIORITY" check would have caught #1, #4, and probably #5 at startup. Without it those become field failures.

**Fix.** Define `configASSERT(x)` as `configASSERT(x)` → `if(!(x)) taskDISABLE_INTERRUPTS(); for(;;);` (or a debugger breakpoint) in `FreeRTOSConfig.h` during development.

---

## MINOR / PORTABILITY

### 16. `%lu` with `uint32_t`

Works on ARM EABI (`unsigned long` is 32-bit) but is not portable. Use `PRIu32` from `<inttypes.h>`, or cast to `unsigned long`.

### 17. Redundant `== pdTRUE` test / `strlen` re-scan
With `portMAX_DELAY` the receive can only return `pdTRUE`; and #8's fix removes the second pass. Cleanup.

### 18. `vTaskStartScheduler()` fall-through
`for(;;);` after it is correct, but make it obvious the scheduler never returns (`configASSERT(0)` or a watchdog kick) — if it *does* return, the heap was too small.

---

# Corrected code

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <inttypes.h>

static QueueHandle_t    adcQueue;
static SemaphoreHandle_t spiLock;

#define ADC_QUEUE_LEN       16u
#define ADC_PROC_STACK      256u            /* words, not bytes — see bug #9 */

static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

/* ------------------------------------------------------------------ */
void ADC_IRQHandler(void)
{
    uint16_t     val;
    BaseType_t   woken = pdFALSE;

    if (ADC1->SR & ADC_SR_OVR) {            /* overrun: drop + clear (bug #13) */
        ADC1->SR = ~ADC_SR_OVR;
    }

    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;           /* DR read clears EOC */
        sampleCount++;                      /* before publishing (bug #12) */

        if (xQueueSendToBackFromISR(adcQueue, &val, &woken) != pdPASS) {
            droppedCount++;                 /* bug #3: explicit overflow policy */
        }
    }

    portYIELD_FROM_ISR(woken);              /* bug #11 */
}

/* ------------------------------------------------------------------ */
void ProcessTask(void *arg)
{
    for (;;) {
        uint16_t v;
        char     buf[64];
        uint32_t total;
        int      n;

        (void)xQueueReceive(adcQueue, &v, portMAX_DELAY);   /* bug #17 */

        taskENTER_CRITICAL();                /* consistent snapshot (bug #12) */
        total = sampleCount;
        taskEXIT_CRITICAL();

        n = snprintf(buf, sizeof buf,                     /* bug #8 */
                     "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, total);
        if (n <= 0 || (size_t)n >= sizeof buf) {
            continue;                                   /* truncated: don't send */
        }

        if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
            (void)SPI_Write(buf, (unsigned)n);           /* bug #14: check it */
            xSemaphoreGive(spiLock);
        }
    }
}

/* ------------------------------------------------------------------ */
int main(void)
{
    Board_Init();          /* clocks, GPIO, ADC, SPI */

    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));   /* bugs #5, #10 */
    configASSERT(adcQueue != NULL);

    spiLock = xSemaphoreCreateMutex();                           /* bugs #6, #7 */
    configASSERT(spiLock != NULL);

    /* ISR must be at or below the max syscall priority (bug #4) */
    NVIC_SetPriorityGrouping(NVIC_PRIOGROUP_ALL_PREEMPT);
    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc",
                             ADC_PROC_STACK, NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();

    configASSERT(NULL);   /* only reachable if the heap was too small */
    for (;;);
}
```

---

## The three rules this code broke

1. **From an ISR: `...FromISR()` APIs only, never block, handle "full", and yield at the end.**
2. **An ISR may only call FreeRTOS code if its NVIC priority is numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`.**
3. **Queue item size must exactly match the object; task stacks must be sized for `printf`-family calls.**