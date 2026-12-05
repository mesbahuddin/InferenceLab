<thinking>
We need to find every bug. Let's go through carefully.

Code: FreeRTOS Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5.

Bugs:

1. **ADC IRQ uses xQueueSend (non-ISR-safe API) from ISR** → should use `xQueueSendFromISR`. Also must pass `pxHigherPriorityTaskWoken` and call `portYIELD_FROM_ISR()`. Using non-FromISR version in an ISR leads to assertion failure (configASSERT checks xPortIsInsideInterrupt) or corruption of list lock / scheduler state. Fix: use `xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken)` and `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)`.

2. **NVIC priority 0 is above (more urgent than) max syscall priority 5.** Priority 0 means the ISR can preempt FreeRTOS critical sections / API calls → race conditions. On Cortex-M, priority 0 is highest. Since configMAX_SYSCALL_INTERRUPT_PRIORITY = 5, ISRs must have priority ≥ 5 (numerically equal or greater, i.e., lower urgency). Fix: `NVIC_SetPriority(ADC_IRQn, 5)` (or higher number). Also note on Cortex-M4, priority register only implements top bits (e.g., 8 implemented bits out of 8, or 4 bits — depends). Need to check the number of implemented priority bits and shift; e.g. if only 4 priority bits implemented (16 levels), setting 5 needs `5 << (8 - 4)` = 0x50. Should use configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY and portNVIC_PRIORITY_BITS. Also NVIC_SetPriority grouping: must set priority grouping to 4 bits preempt (NVIC_SetPriorityGrouping / configKERNEL_INTERRUPT_PRIORITY depends on GROUP). Actually configMAX_SYSCALL_INTERRUPT_PRIORITY must be defined consistently with the grouping. Mention it.

3. **sampleCount is a non-volatile shared variable accessed from ISR and task** → race and no visibility. `sprintf` reads it while ISR increments → torn/stale value; also compiler may cache it. Fix: make it volatile and update/read atomically — increment in ISR, and in task use `taskENTER_CRITICAL()` to read (or read only after receiving from queue), or better: pass the count through the queue message, or have the ISR increment and the task copy under critical section. Also consider making it `uint32_t volatile`.

4. **Queue created with item size sizeof(uint32_t) (4 bytes) but ISR sends uint16_t.** Copying 4 bytes from a 2-byte stack variable → reads 2 bytes of garbage out of bounds (actually reads beyond &val). Mismatch. Fix: `xQueueCreate(16, sizeof(uint16_t))` and receive into uint16_t. Or send a uint32_t.

5. **Binary semaphore used as a mutex** → no priority inheritance → priority inversion; also binary semaphores can be given from ISR but that's not the issue. The real bug: using xSemaphoreCreateBinary as a mutex risks priority inversion and deadlock-ish behavior (unbounded inversion). Also should use `xSemaphoreCreateMutex()` (which has priority inheritance) — but note mutexes cannot be taken from ISR. Also with binary semaphore, "give" semantics: a binary semaphore created and never given starts empty — that's fine for a lock; but if a task gives it twice... Actually the main issue is priority inheritance. Also xSemaphoreCreateMutex is safer. Additionally, if the lock must also be usable from an ISR, use counting semaphore with max count 1.

6. **Task stack size 64 words** — On Cortex-M FreeRTOS, stack depth is in words (uint32_t). 64 words = 256 bytes. `ProcessTask` declares `char buf[64]` plus locals plus FreeRTOS context + sprintf. `sprintf` with float off still uses substantial stack (vsnprintf can use 100+ bytes; even integer formatting uses tens of bytes). This will overflow → stack corruption. Fix: increase stack to at least 256 words (128+), verify with `uxTaskGetStackHighWaterMark`, and use `configCHECK_FOR_STACK_OVERFLOW`. Note: if port uses bytes for stack depth (some ports, e.g., some use stack depth in words per docs). FreeRTOS docs: usStackDepth is in words for most ports (e.g., ARM Cortex-M uses words). Mention that even if bytes, still too small.

7. **Queue creation return value not checked** — malloc may fail → NULL queue handle → sending to NULL. Check both handles.

8. **ADC_IRQHandler doesn't clear the interrupt flag / ADC status (EOC)** → interrupt storm: infinite re-entry, watchdog/system lockup. Fix: clear the ADC EOC/ENDSAT flag (or read the appropriate status register) before/after reading DR.

9. **Reading ADC1->DR only** — if DMA/multiple channels or overrun (OVR) flag set, ... maybe minor. Also, reading DR may need to be preceded by clearing flag. Also missing `ADC1->SR = ~ADC_FLAG_EOC`.

10. **sampleCount++ in ISR is not atomic but only ISR writes it** — that's fine alone, but the task reads it concurrently → see bug 3. Also better: increment inside critical section, or make the task read it atomically.

11. **sprintf instead of snprintf** — buf is 64 bytes; with large sampleCount value... "ADC=65535 total=4294967295\r\n" is about 30 chars, fine, but sprintf is unsafe; use snprintf(buf, sizeof buf, ...). Also `%lu` for uint32_t — on ARM, uint32_t is unsigned long? On ARM (arm-none-eabi), `uint32_t` is `unsigned long` in newlib? Actually for arm-none-eabi newlib, uint32_t is `unsigned int`? Let's think: In arm-none-eabi newlib, `stdint.h` defines uint32_t as `unsigned long` for... Hmm. For ARM Cortex-M (arm-none-eabi-gcc), `int32_t` is `long` in older newlib; it's `int` in newer? Actually there's a known mismatch: arm-none-eabi defines `int32_t` as `long` (because `__INT32_TYPE__` is `long`? no). Let me recall: For arm-none-eabi-gcc, `__INT32_TYPE__` is `long int`? I believe for arm-none-eabi, `int` is 32-bit and `__INT32_TYPE__` is `long int`. Yes — historically arm-none-eabi-gcc defines `__INT32_TYPE__` as `long int`, so `%lu` works. But it's still worth mentioning to use PRIu32 for portability. It's a minor nit; I'll mention it as a minor/portability note. Also `%u` for uint16_t promoted to int — `%u` expects unsigned int; uint16_t promotes to int, which is technically fine for values ≤ INT_MAX but technically UB-ish; use `%u` with cast to unsigned. Minor.

12. **strlen(buf) after sprintf** — works but O(n); use returned length from snprintf. Minor.

13. **Interrupt priority vs. the task priority / configMAX_SYSCALL... Also ADC IRQ priority 0 means it can preempt the Idle/critical sections.** Already covered.

14. **The ISR sends to a queue that may be full → data loss silently.** With `portMAX_DELAY` in an ISR, the non-FromISR send would block forever → hang. Even with FromISR, if queue full, items dropped. Should handle overflow: increment dropped counter, or use larger queue, or DMA with circular buffer. Mention.

15. **No `configASSERT` / ISR safety; also `xQueueSendFromISR` requires the queue not be used elsewhere...** fine.

16. **Missing NVIC priority setting before enabling** — order is fine here (set priority then enable). OK.

17. **main: no idle task/hook, missing `configCHECK_FOR_STACK_OVERFLOW`** — not a bug per se.

18. **xTaskCreate return value unchecked** — creation failure.

19. **ADC IRQ priority must also be ≥ ... and the FreeRTOS kernel's own priorities (PendSV/SVC) must be lowest.** Mention configKERNEL_INTERRUPT_PRIORITY.

20. **Potential issue: `xSemaphoreGive`/`xSemaphoreTake` used in task — fine, blocking versions allowed from tasks.** OK.

21. **`SPI_Write` may block indefinitely while holding the lock** → if SPI hangs, everything hangs. Design note.

22. **Race: `sampleCount` read while the ISR could be in the middle... covered.

23. **Also: reading the queue with portMAX_DELAY inside an if — if it times out it's pdFALSE; portMAX_DELAY never times out. Fine.

24. **Binary semaphore give from task after take — fine. But if a task is deleted or an error path returns while holding the lock → leak. Note.

25. **Priority 0 also on Cortex-M with 4 priority bits: 0 is valid but above max syscall. Covered.

26. **The task priority 2 vs. ... fine.

27. **ADC IRQ: not disabling interrupt during queue access etc. — FromISR API handles it.

28. **Missing `volatile` on queue handles? They're only written in main before scheduler start; fine. But if written later, need care.

Also: `xQueueCreate` returns handle; queue length 16 with sizeof mismatch.

Also, potential bug: the ISR is named ADC_IRQHandler but the vector may need `ADC1_IRQHandler` depending on startup file — that's a linker-level naming bug: if the startup file's vector table declares `ADC1_IRQHandler`, defining `ADC_IRQHandler` means the default handler runs. Worth mentioning as "check name matches startup vector table."

Also: NVIC_SetPriority(ADC_IRQn, 0) — need `NVIC_SetPriorityGrouping` set to 4-bit preempt so that 5 means 5. If GROUP has fewer preempt bits implemented... On Cortex-M4 with 4 priority bits, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 requires 4 preempt bits minimum (values 0-15). Fine. But if library uses 3 bits (8 levels), 5 needs shifting. Mention configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY and portNVIC_... macros; FreeRTOS's `portNVIC_INT_CTRL_REG` etc. In FreeRTOS, `NVIC_SetPriority` (CMSIS) takes the raw value; you must pass `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` shifted appropriately: `portNVIC_SET_PRIORITY`? Actually the standard idiom: `NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY)` only works if the macro is defined in the "application-visible" (unshifted) form. FreeRTOS's `FreeRTOSConfig.h` typically defines `configMAX_SYSCALL_INTERRUPT_PRIORITY` as the shifted value and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` as the unshifted. Actually in FreeRTOS: `configMAX_SYSCALL_INTERRUPT_PRIORITY` is the raw value to write into the register (shifted), and `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is the application-level value. Let me be accurate: In FreeRTOS's ARM CM4F port docs: "configMAX_SYSCALL_INTERRUPT_PRIORITY ... should be set to the same value as configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY but shifted". Hmm. The docs say: `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is used in the demo config files and equals the numeric priority as understood by the library, and `configMAX_SYSCALL_INTERRUPT_PRIORITY` must be shifted left by (8 - portNVIC_PRIO_BITS)... Actually the CM4F port has:

```
#define configMAX_SYSCALL_INTERRUPT_PRIORITY 5 // 5 as an absolute priority.  /* 0x50 as a platform priority. */
```
Hmm, in FreeRTOSConfig.h for Cortex-M4 (e.g., LPCXpresso1769 demo):
```
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  5 // 5 as an absolute priority.  /* 0x50 as a platform priority. */
```
And in the port, `vPortValidateInterruptPriority` uses `ucCurrentPriority = portNVIC_GET_PRIORITY...` etc. So the config value must be the shifted platform value. So passing 5 when only, say, 4 bits implemented → 5 might be an invalid/aliased value. Anyway, the point: make sure the value written is the platform priority (shifted), and it must be ≥ configMAX_SYSCALL_INTERRUPT_PRIORITY numerically. I'll present it correctly but not over-claim.

Let me also consider: Is there a bug with `xSemaphoreCreateBinary` initial state? A binary semaphore created with xSemaphoreCreateBinary is initially "not available" (empty). So first Take blocks until Give. Fine as a mutex. Good — but note if it were a counting semaphore with initial count 1... fine.

Another: The task uses `xSemaphoreTake(spiLock, portMAX_DELAY)` then `SPI_Write`. If SPI_Write internally calls a blocking FreeRTOS function... fine.

Another: Missing `vTaskSuspendAll`? no.

Another subtle: **sampleCount++ in ISR is a non-atomic RMW but only ISR does it — OK. But ProcessTask reads it non-atomically while ISR modifies → could read a torn value on 32-bit? No tearing on 32-bit aligned. But it's not volatile → compiler may hoist out of loop? It's inside a loop and sprintf is opaque, so compiler must reload. Still, volatile needed for correctness with -O2 in some cases; the real problem is the logical race (count printed may not include current sample) — minor. Actually more importantly it's UB-ish data race in C. I'll list it as a real bug: non-volatile shared variable, and read without critical section.

Let me also mention **ADC ISR reads DR once but doesn't handle DMA/overrun** — optional.

Also: **No check that xQueueReceive succeeded... fine.

Also: **main() calls xTaskCreate before scheduler start — fine.

Also: **The ISR could starve everything? no.

Also **the `for(;;)` after vTaskStartScheduler is fine.

Also: **`static` file-scope handles accessed from ISR — fine.

One more: **The queue length 16 and ISR producer rate vs task consumer rate** — if the task blocks on SPI, the queue can overflow and samples are dropped silently; no overflow handling. Mention as design/robustness bug.

Also: **Interrupt priority 0 also preempts the FreeRTOS critical sections which use BASEPRI at configMAX_SYSCALL... So even the queue's internal critical section could be interrupted → list corruption. Yes.

Also possibly: **sprintf on a newlib target pulls in malloc / locale locking → not ISR-safe but it's in task, fine. But note stack usage.

Let me also note that if the ADC IRQ needs to be able to wake the task, need portYIELD_FROM_ISR — covered.

Now let's structure the answer:

- Summary table of bugs (severity).
- Detailed each: bug, failure mode, fix.
- Then corrected code.
- Then remaining design notes / config checklist.

Let me write the corrected code:

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"

#define ADC_QUEUE_LEN  16
#define SAMPLE_MSG     ...

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;      /* written only in ISR */
static volatile uint32_t  droppedCount;

void ADC1_IRQHandler(void)   /* name MUST match the vector table */
{
    /* 1. clear the conversion-complete flag BEFORE/AFTER reading DR,
          otherwise the NVIC line stays asserted -> interrupt storm */
    if (ADC1->SR & ADC_SR_EOC) {
        uint16_t val = (uint16_t)(ADC1->DR & 0xFFFFu);

        BaseType_t xHigherPriorityTaskWoken = pdFALSE;
        sampleCount++;

        /* 2. FromISR API only, and 3. item size must match */
        if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
            droppedCount++;   /* queue full: consumer too slow */
        }
    } else {
        /* overrun / spurious: clear and count */
        ADC1->SR = ~ADC_SR_OVR;  (device specific)
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Task:

```c
void ProcessTask(void *arg)
{
    char buf[64];
    for (;;) {
        uint16_t v;
        uint32_t n;
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) != pdTRUE) continue;

        taskENTER_CRITICAL();          /* short: 32-bit read, no blocking calls */
        n = sampleCount;
        taskEXIT_CRITICAL();

        xSemaphoreTake(spiLock, portMAX_DELAY);
        int len = snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n",
                           (unsigned)v, (unsigned long)n);
        SPI_Write(buf, len);
        xSemaphoreGive(spiLock);
    }
}
```

main:

```c
int main(void)
{
    spiLock  = xSemaphoreCreateMutex();          /* priority inheritance */
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(uint16_t));
    configASSERT(spiLock && adcQueue);

    NVIC_SetPriorityGrouping(...); /* e.g. 4 bits preempt */
    NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); /* shifted platform value, >= 5 */
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
    vTaskStartScheduler();
    for(;;);   /* only reached if the heap was too small for idle+timer */
}
```

Also config checklist:
- configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 (platform value 0x50 if 4 prio bits? careful). Actually let's phrase: "the value you write with NVIC_SetPriority must be the same units FreeRTOS uses; if configMAX_SYSCALL_INTERRUPT_PRIORITY is 5 as a platform value use it directly, otherwise use portNVIC ... shift by (8 - portNVIC_PRIO_BITS)".
- Kernel IRQ priorities (PendSV, SVC, SysTick) must be numerically ≥ 5 (lowest).
- configCHECK_FOR_STACK_OVERFLOW = 2, configASSERT defined, configUSE_MUTEXES=1 (needed for xSemaphoreCreateMutex — actually with xSemaphoreCreateMutex requires configUSE_MUTEXES=1 or configUSE_RECURSIVE_MUTEXES).
- Also note: mutex requires configUSE_MUTEXES; if not enabled, use counting semaphore with priority inheritance? Counting semaphore has no inheritance. Or use a mutex.
- Also note: if using FreeRTOS+ with `configSUPPORT_STATIC_ALLOCATION`.
- Note about heap_4 vs heap_5.

Also add: `SPI_Write` must not call non-ISR APIs while ... it's in a task, fine. But it must not be called with interrupts... fine.

Also potential bug: **the priority-0 ISR also can preempt another ISR/critical section, and can break the "no ISR above max syscall" rule → the queue's linked list can be corrupted mid-operation.**

Also: **`sampleCount` is incremented after the queue send; the consumer may read the count before incrementing it** — off-by-one in reported total. Minor logical bug. Better increment before send, or include count in the message.

Another subtle bug: `sprintf(buf, ...)` with `strlen(buf)` — SPI_Write called with the length; if the string contains NUL... fine.

Another: the `%lu` and `uint32_t` — mention.

Another: **`char buf[64]` and `uint16_t v` in the task with 64-word stack: overflow.**

Another: **the task never checks xQueueReceive timeout — portMAX_DELAY never times out, but if configINCLUDE... fine.

Another: **No `vPortDefineHeapRegions` / heap size — not a code bug.

Another potential: **the ISR reads DR without checking that the ADC is enabled / DMA — device-specific.

Another: **missing `ADC_IRQHandler` vs `ADC1_IRQHandler` naming** — include.

Another: **Interrupt priority 0 with GROUP settings: if NVIC priority grouping gives 0 bits of subpriority, fine.

Another: **Binary semaphore: if `SPI_Write` can be called from an ISR too, then binary sem give from ISR is allowed but take from ISR is not. Not in this code.

I think we should also mention: `xSemaphoreGive(spiLock)` should be checked / use `configASSERT`. And that if any error path exists, unlock.

Let me also mention: **Using `portMAX_DELAY` in an ISR (the non-FromISR send) — in addition to the assertion, if the queue is full FreeRTOS would try to block the ISR → the scheduler would try to context switch from an interrupt with no way to return → hang. Covered in bug 1.

Also: **ADC IRQ priority 0 means it can preempt a critical section that is protecting the queue → corruption even if you switch to FromISR API. So must fix priority too.

One more potential bug: **`sampleCount` should also be protected against being read as part of a multi-word update? no, single word.

Also worth mentioning: **The `static` handles are not initialized before the ADC interrupt is enabled?** Actually NVIC_EnableIRQ(ADC_IRQn) is called after adcQueue creation, but the ADC peripheral itself may already be running from a previous boot / or the ISR might fire before adcQueue is assigned? Order: handles created, then priority, then enable. OK. But if the ADC is already converting from bootloader code and its NVIC enable bit... enable happens after assignment, fine. However, if `xQueueCreate` fails (NULL) → ISR sends to NULL. Covered.

Hmm, one more: **Enabling the IRQ before the ADC peripheral's flags are cleared** → immediate spurious interrupt. Minor.

Also: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` — the rule is that any interrupt that calls a FromISR API must have priority value numerically >= 5 (i.e., less urgent). And interrupts that don't call FreeRTOS APIs can be higher (0-4) but then they must not touch FreeRTOS objects.

Let me also mention `portYIELD_FROM_ISR` vs `taskYIELD_FROM_ISR` deprecation.

I'll write the answer now, organized with a bug list table then details, then fixed code, then config checklist. Keep it thorough but readable. Use headers.

Count the bugs — I'll number them ~14-16.

Let me order by severity:

Critical (will corrupt/crash):
1. `xQueueSend(..., portMAX_DELAY)` called from an ISR → must be `xQueueSendFromISR` + `pxHigherPriorityTaskWoken` + `portYIELD_FROM_ISR`.
2. NVIC priority 0 < configMAX_SYSCALL_INTERRUPT_PRIORITY (5) → ISR can preempt critical sections; also may be an unimplemented priority level depending on PRIO_BITS. Fix to 5 (platform units).
3. Queue item size mismatch (uint32_t vs uint16_t).
4. Interrupt flag never cleared → interrupt storm / livelock.
5. Task stack 64 (words) too small for buf[64] + sprintf.
6. `sprintf` unbounded into 64-byte buffer (and strlen instead of return value) → overflow risk.
7. Binary semaphore used as mutex → no priority inheritance → priority inversion / unbounded blocking; use xSemaphoreCreateMutex (needs configUSE_MUTEXES=1).
8. `sampleCount` shared ISR/task, not volatile, no critical section → data race, stale/torn reads.

Medium:
9. No NULL checks on xQueueCreate/xSemaphoreCreate/xTaskCreate return values.
10. Queue-full silently drops samples; no overflow counter / no strategy (also portMAX_DELAY in ISR would block forever if it were legal).
11. sampleCount++ after send → off-by-one in reported total; also better to publish count in the message or read atomically.
12. `%lu`/`%u` format mismatches for uint32_t/uint16_t (portability; use PRIu32 / cast).
13. IRQ handler name must match the vector table (`ADC1_IRQHandler` on many STM32-style startup files) else the default handler runs and you get an infinite fault/loop.
14. Missing error/overrun handling for ADC (OVR flag), and no clearing of stale flags before enabling the IRQ.
15. Lock not released on error paths / no assert; also SPI_Write blocking forever under lock.
16. Priority grouping / kernel interrupt priority config not set (PendSV/SVC/SysTick must be lowest).

Also mention config: configCHECK_FOR_STACK_OVERFLOW, configASSERT, configUSE_MUTEXES, and FreeRTOS heap size for 16*4 + TCB.

I'll write the final answer with code. Also add a short "how to verify" section maybe.

Let me write it.

For the NVIC priority shift detail: On a Cortex-M4 with 4 implemented priority bits, valid platform values are 0x00,0x10,...0xF0. Writing 5 directly gives 0x05, which aliases to priority level 0 (since only the top 4 bits matter). That's a great point: **`NVIC_SetPriority(ADC_IRQn, 0)` vs 5 — if only 4 bits implemented, writing 5 writes 0x05 which is truncated to 0x00 = priority 0** → still above max syscall. That's a real trap worth calling out. Good.

Also note that `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` in the problem statement is presumably the platform value; if PRIO_BITS = 4 then 5 is not a valid platform value either (must be multiple of 0x10). So the fix: use `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` and shift: `NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8 - portNVIC_PRIO_BITS))`. FreeRTOS's FreeRTOS.h for CM4F actually does: in `portMACRO_HEALPER...`? There's `configMAX_SYSCALL_INTERRUPT_PRIORITY` and the port's `vPortValidateInterruptPriority()` asserts. I'll mention that FreeRTOS provides `vPortValidateInterruptPriority` when configASSERT is on — it will catch this.

Alright, write.

Also one more possible bug: the ISR increments `sampleCount` (non-atomic read-modify-write) — only one writer, so fine. But if two ISRs... no.

Also: `xQueueReceive` returning pdTRUE — fine.

Also: task priority 2 while SPI_Write might need higher? nah.

Write final answer.
</thinking>

# Bug Hunt — FreeRTOS Cortex‑M4 ADC/SPI pipeline

Below: a severity‑ordered list, then a corrected implementation, then the `FreeRTOSConfig.h` checklist that makes the fixes actually work.

---

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend()` called from an ISR | **Critical** — corrupts kernel lists / hangs |
| 2 | Missing `pxHigherPriorityTaskWoken` + `portYIELD_FROM_ISR()` | **Critical** — missed/late wake‑up |
| 3 | ADC IRQ priority `0` < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | **Critical** — preempts critical sections |
| 4 | Priority value written in the wrong units (unshifted `5` ≡ `0` with 4 PRIO bits) | **Critical** — silently priority 0 anyway |
| 5 | Queue item size `uint32_t`, but sender/receiver use `uint16_t` | **Critical** — copies 4 bytes off a 2‑byte object |
| 6 | ADC interrupt flag never cleared → interrupt storm | **Critical** — system livelock |
| 7 | Task stack = 64 words with `char buf[64]` + `sprintf` | **Critical** — stack overflow |
| 8 | `sprintf()` into a fixed 64‑byte buffer | **High** — unbounded write |
| 9 | Binary semaphore used as a mutex (no priority inheritance) | **High** — unbounded priority inversion |
| 10 | `sampleCount` shared ISR↔task, non‑`volatile`, unlocked | **High** — data race / stale reads |
| 11 | No NULL checks on `xQueueCreate`/`xSemaphoreCreate`/`xTaskCreate` | **Medium** — NULL handle deref in ISR |
| 12 | Queue‑full silently drops samples; no overflow policy | **Medium** — lost data, no diagnostics |
| 13 | `sampleCount++` *after* the send → reported total is off by one | **Low** |
| 14 | `%u`/`%lu` vs `uint16_t`/`uint32_t` | **Low** — portability/UB |
| 15 | Handler name `ADC_IRQHandler` may not match the vector table | **Medium** |
| 16 | No ADC overrun/spurious‑flag handling; stale flags before enabling IRQ | **Medium** |
| 17 | Lock held across a blocking `SPI_Write` with no timeout/error path | **Medium** |
| 18 | Priority grouping / kernel IRQ priorities unspecified | **Medium** |

---

## Details

### 1. `xQueueSend(adcQueue, &val, portMAX_DELAY)` inside an ISR

**Failure mode:** The `*FromISR` variants exist because the blocking versions call `vTaskSuspendAll()`/`xTaskResumeAll()`, touch `xSuspendedTaskList`, and assume they run in task mode. With `configASSERT` enabled you get an immediate assert from `xPortIsInsideInterrupt()`/`prIsAllowedToBlockFromISR`. With asserts compiled out, if the queue is full the kernel tries to *block the interrupted context* — the scheduler will "switch" to a task on top of an interrupt with no valid return path: hang or corrupt stack. Even when the queue isn't full it corrupts the ready/blocked list bookkeeping.

**Fix:** Use `xQueueSendFromISR()` and propagate the wake‑up request:

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
    droppedCount++;
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);   /* see #2 */
```

Note `portMAX_DELAY` is meaningless here — the FromISR call must be given `&xHigherPriorityTaskWoken` instead.

---

### 2. No `portYIELD_FROM_ISR()` after waking a higher‑priority task

**Failure mode:** `ProcessTask` is at priority 2. If the ISR makes it runnable, and the ISR was itself interrupted at a priority below the task, no PendSV is pended, so the task doesn't run until the next SysTick (up to `configTICK_RATE_HZ` of extra latency) — or, on ports where the ISR returns to a same/higher‑priority context, potentially much later. Under a fast ADC rate the queue drains into the ISR path and you get latency jitter and overflow.

**Fix:** Call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` (equivalently `portEND_SWITCHING_ISR`) at the end of every handler that calls a `*FromISR` API. Unconditional `portYIELD_FROM_ISR(pdTRUE)` also works but costs an extra context switch.

---

### 3. `NVIC_SetPriority(ADC_IRQn, 0)` — above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Failure mode:** On Cortex‑M, **numerically lower = more urgent**. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means "the most urgent interrupt allowed to call FreeRTOS API". Priority 0 preempts FreeRTOS critical sections, which on this port are implemented with `BASEPRI = configMAX_SYSCALL_INTERRUPT_PRIORITY`. So the ADC ISR can fire in the middle of `uxListRemove()`/`vListInsertEnd()` inside `xQueueSendFromISR()` and corrupt a linked list → later `configASSERT` failure, task list corruption, or a task running with a garbage stack pointer. It also breaks the idle/critical‑section timing guarantees.

**Fix:** `NVIC_SetPriority(ADC_IRQn, 5)` (or anything numerically ≥ 5). Conversely, if you *want* a 0‑priority hard‑real‑time ISR, it must never touch a FreeRTOS object — it can only write to a lock‑free ring buffer that a priority‑5 ISR or a task consumes.

---

### 4. Priority value passed in the wrong units

**Failure mode:** Many Cortex‑M4 parts implement only 4 priority bits, so the register only compares the top 4 bits. Writing `5` (`0x05`) is truncated to `0x00` — **still priority 0**, i.e. the bug in #3 survives the "fix". Also, `configMAX_SYSCALL_INTERRUPT_PRIORITY` as defined in `FreeRTOSConfig.h` is normally the *platform* (shifted) value, while `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` is the human‑readable one.

**Fix:**

```c
#define APP_MAX_IRQ_PRIORITY  5u
NVIC_SetPriority(ADC_IRQn,
    (APP_MAX_IRQ_PRIORITY << (8u - portNVIC_PRIO_BITS)) & 0xFFu);  /* 0x50 */
```

Or define `configMAX_SYSCALL_INTERRUPT_PRIORITY` already shifted and use it directly. Enable `configASSERT` — the port's `vPortValidateInterruptPriority()` will catch both #3 and #4 at runtime.

---

### 5. Queue item size mismatch: `xQueueCreate(16, sizeof(uint32_t))` but `uint16_t val`

**Failure mode:** `xQueueSendFromISR` does `memcpy` of `uxItemSize` = 4 bytes from `&val`, which is a 2‑byte stack object in the ISR frame. It reads 2 bytes of adjacent stack/register‑save area as garbage — the top half of every sample is random, and the received `uint16_t v` is actually the *low* word of a 4‑byte slot (works by luck), while any consumer expecting `uint32_t` gets garbage. It's also undefined behaviour the compiler is free to exploit (aliasing/vectorisation).

**Fix (pick one side and make it consistent):**

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   /* matches uint16_t val */
```
or send/receive a `uint32_t` (and pack the sample counter in, see #13).

---

### 6. The ADC interrupt flag is never cleared

**Failure mode:** Reading `ADC1->DR` typically does not clear `EOC`/`ENDSAT`/`DONE`. If the flag stays set the NVIC line stays asserted → the handler re‑enters forever. The main loop and `ProcessTask` never run; the watchdog resets the board. This is the classic "ADC IRQ eats 100% CPU" bug.

**Fix:** Clear the source flag (write‑1‑to‑clear / read‑then‑write the status reg per your reference manual) inside the handler, and clear pending flags + `NVIC_ClearPendingIRQ(ADC_IRQn)` before `NVIC_EnableIRQ()`:

```c
void ADC1_IRQHandler(void)
{
    uint32_t sr = ADC1->SR;
    if (sr & ADC_SR_EOC) {
        uint16_t val = (uint16_t)ADC1->DR;      /* reading DR clears EOC on some parts */
        ADC1->SR = ~ADC_SR_EOC;                 /* or clear explicitly if not auto-clearing */
        ...
    }
    if (sr & ADC_SR_OVR) { overrunCount++; ADC1->SR = ~ADC_SR_OVR; }
}
```

---

### 7. Task stack of 64 words with `char buf[64]` and `sprintf`

**Failure mode:** On the Cortex‑M port `usStackDepth` is in **words** (4 bytes) → 256 bytes total. `buf[64]` = 64 bytes, plus the saved context/frame for `ProcessTask`, plus `sprintf`'s internals (newlib's `_svfprintf_r` alone commonly uses 100–200 bytes of frame, more with `%lu`/64‑bit support). Result: stack overflows into the heap or the next TCB → corrupted control block, "stack overflow" hook never even reached because the corruption is silent.

**Fix:** Size the stack properly (≥ 256 words / 1 KiB here is a safe start), and enable `configCHECK_FOR_STACK_OVERFLOW = 2` plus `vApplicationStackOverflowHook()`. Better: don't use `sprintf` in a small task at all (see #8). Verify empirically with `uxTaskGetStackHighWaterMark()`.

---

### 8. `sprintf(buf, ...)` into `char buf[64]`, then `strlen(buf)`

**Failure mode:** No bound checking. Today the output is short, but the moment someone adds a timestamp, channel name, or a wider counter, you get a stack/`.bss` smash. Also `strlen` re‑walks the string (and is wrong if the payload ever contains a NUL, e.g. binary data).

**Fix:**

```c
int len = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n",
                   (unsigned)v, (unsigned)n);
if (len > 0) {
    SPI_Write(buf, (len < (int)sizeof buf) ? len : (int)sizeof buf - 1);
}
```

---

### 9. `xSemaphoreCreateBinary()` used as a mutual‑exclusion lock

**Failure mode:** A binary semaphore has **no priority inheritance**. If a low‑priority task holds the SPI lock and a mid‑priority task becomes runnable and calls `SPI_Write` directly (or the medium task preempts the holder while it holds the lock), the holder cannot run to completion → the medium‑priority task blocks on the lock forever while preempting the owner. That is unbounded priority inversion and the lock becomes effectively deadlocked. Binary semaphores are also give‑able from ISRs, which invites accidental double‑gives that "unlock" a task that never locked.

**Fix:** Use a real mutex (needs `configUSE_MUTEXES = 1`, or `configUSE_RECURSIVE_MUTEXES = 1`):

```c
spiLock = xSemaphoreCreateMutex();
```

A mutex is not ISR‑takeable/giveable — which is correct here, since only tasks use it. If you truly need ISR use, use a counting semaphore with max count 1, but you lose inheritance either way.

---

### 10. `sampleCount` is a shared, non‑`volatile`, unlocked variable

**Failure mode:** Written in the ISR, read in the task by `sprintf`. Two problems: (a) without `volatile` the compiler may cache it across the loop or reorder the read relative to the queue operation (legal, since it can't see the ISR); (b) the read is not atomic w.r.t. the ISR increment, so the printed total is a torn/stale value, and in a C‑memory‑model sense it's a data race (UB). Also, `sampleCount` is *only* ever written by one ISR, so `++` itself is fine — the race is on the read side.

**Fix:** Make it `volatile` and read it inside a short critical section (no blocking calls inside), or better, carry the counter inside the queue message so no shared state is needed:

```c
static volatile uint32_t sampleCount;
...
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
```

---

### 11. No return‑value checks on the RTOS object creators

**Failure mode:** `xQueueCreate`/`xSemaphoreCreateBinary`/`xTaskCreate` return NULL/pdFAIL when the heap is exhausted. Then `ADC_IRQHandler` posts to a NULL queue → NULL deref inside `xQueueGenericSend` → hard fault from interrupt context. `vTaskStartScheduler()` may also fail if it can't create the idle task, and you fall into `for(;;)` with no idea why.

**Fix:**

```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock  != NULL);
configASSERT(xTaskCreate(...) == pdPASS);
```
plus a `vApplicationMallocFailedHook()`, and make sure `configTOTAL_HEAP_SIZE` covers 16 × 4 bytes of queue + TCBs + stacks.

---

### 12. Queue‑full is silently ignored; no overflow policy

**Failure mode:** 16 samples of buffer. `ProcessTask` blocks on the SPI lock and on `SPI_Write` (slow, blocking). If the ADC produces faster than that, the queue fills and `xQueueSendFromISR` returns `pdFALSE` — samples vanish with no indication, and the "ADC=" stream quietly skips values. In the original code (with `portMAX_DELAY`) it's far worse: an ISR that tries to block.

**Fix:** Decide the policy explicitly:
* count and report drops (`droppedCount++`), and/or
* enlarge the queue / decouple with DMA into a circular buffer, and/or
* coalesce: on full, **overwrite the oldest** sample (`xQueueOverwrite` on a length‑1 queue) if you want latest‑value semantics,
* and/or raise `ProcessTask`'s priority / make `SPI_Write` non‑blocking (DMA + event‑driven).

---

### 13. `sampleCount++` happens *after* the send

**Failure mode:** The consumer can be woken and read `sampleCount` before the increment lands, so the first printed `total=` is one behind (and the value races with the sample it describes). Off‑by‑one/logically inconsistent telemetry.

**Fix:** Increment before posting, or better, send a struct so the count and sample are consistent:

```c
typedef struct { uint16_t value; uint32_t index; } adc_msg_t;
```
(one atomic‑ish 4‑byte payload, single memcpy, no shared variable at all).

---

### 14. Format specifiers don't match the types

**Failure mode:** `"%u"` with `uint16_t` (promoted to `int`, not `unsigned int`) and `"%lu"` with `uint32_t`. On `arm-none-eabi` `uint32_t` happens to be `unsigned long`, so it works — but it breaks the moment you port to a toolchain/libc where `uint32_t` is `unsigned int` (or where newlib's nano variants differ), producing garbage or a crash in the formatter.

**Fix:** `%" PRIu32 "` for `uint32_t` and cast the 16‑bit value: `(unsigned)v` with `%u`.

---

### 15. `ADC_IRQHandler` may not be the vector‑table name

**Failure mode:** If the startup file / device header declares the vector as `ADC1_IRQHandler` (STM32‑style) and you define `ADC_IRQHandler`, the linker resolves the vector to the default `Default_Handler` (infinite loop) or, with weak aliases, your function is never called at all. Symptom: no interrupts, or an immediate hang into the dead loop.

**Fix:** Match the name in the startup/vector table exactly, and add `configASSERT`‑time verification (e.g. check that the vector slot doesn't point at `Default_Handler`).

---

### 16. No overrun / spurious‑interrupt handling, and stale flags before enabling

**Failure mode:** If an overrun (`OVR`) or injected‑conversion flag is set, the handler may return without clearing it → interrupt storm (same class as #6). Also `NVIC_EnableIRQ()` with a previously latched pending flag (e.g. after a soft reset that didn't clear peripheral state) fires the ISR before the queue is fully exercised.

**Fix:** Read the status register once, dispatch on the flags, clear *all* flags the handler doesn't consume, and `NVIC_ClearPendingIRQ(ADC_IRQn)` (plus reset ADC/DMA flags) before enabling.

---

### 17. Lock held across a blocking, unbounded `SPI_Write`

**Failure mode:** `SPI_Write()` presumably busy‑waits or blocks. If the SPI peripheral wedges (CS stuck, DMA never completes, slave not ready), every task blocks on `spiLock` forever with `portMAX_DELAY` → whole system stalls with no watchdog visibility. Also, any future early‑`return`/error path that forgets `xSemaphoreGive` leaks the lock permanently.

**Fix:** Give the take a finite timeout and use the result:

```c
if (xSemaphoreTake(spiLock, pdMS_TO_TICKS(100)) == pdTRUE) {
    SPI_Write(buf, len);
    xSemaphoreGive(spiLock);
} else {
    errorCount++;   /* don't proceed holding nothing */
}
```
and structure `SPI_Write` with its own timeout, or move it to a DMA + single "SPI owner task" so there's no lock at all.

---

### 18. Priority grouping and kernel interrupt priorities not configured

**Failure mode:** If `NVIC_SetPriorityGrouping()` leaves sub‑priority bits in place, the numeric value you write to `NVIC_SetPriority()` may not mean what FreeRTOS assumes, and `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` becomes ambiguous. Separately, `SVC`/`PendSV`/`SysTick` must be set to the **lowest** urgency (numerically ≥ 5, typically the maximum) via `configKERNEL_INTERRUPT_PRIORITY`, or PendSV can be preempted mid context switch.

**Fix:** Set grouping so all implemented bits are preemption priority (`NVIC_SetPriorityGrouping(...)` per your CMSIS/device, e.g. 4 bits preempt / 0 bits sub on Cortex‑M4 with 4 PRIO bits), define `configKERNEL_INTERRUPT_PRIORITY` as the lowest level, and let `vPortSetupInterruptController()`/`xPortAssignPriorityMask()` do its job.

---

## Corrected code

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"

#define ADC_QUEUE_LEN     16u
#define PROC_TASK_STACK   256u          /* words, not bytes */
#define SPI_LOCK_TIMEOUT  pdMS_TO_TICKS(100u)

typedef struct {
    uint16_t value;
    uint32_t index;                     /* consistent snapshot, no shared var */
} adc_msg_t;

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;   /* ISR-written only */
static volatile uint32_t  dropCount;
static volatile uint32_t  overrunCount;

/* Name MUST match the vector table (ADC1_IRQHandler on STM32-style parts). */
void ADC1_IRQHandler(void)
{
    const uint32_t sr = ADC1->SR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (sr & ADC_SR_EOC) {
        adc_msg_t msg;
        msg.value = (uint16_t)ADC1->DR;
        ADC1->SR = ~ADC_SR_EOC;                 /* clear BEFORE posting */

        msg.index = ++sampleCount;             /* count first (#13) */

        if (xQueueSendFromISR(adcQueue, &msg, &xHigherPriorityTaskWoken) != pdTRUE) {
            dropCount++;                       /* explicit overflow policy (#12) */
        }
    }

    if (sr & ADC_SR_OVR) {
        overrunCount++;
        ADC1->SR = ~ADC_SR_OVR;                /* avoid interrupt storm (#16) */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);   /* #2 */
}

void ProcessTask(void *arg)
{
    char buf[64];

    for (;;) {
        adc_msg_t msg;

        if (xQueueReceive(adcQueue, &msg, portMAX_DELAY) != pdTRUE) {
            continue;
        }

        if (xSemaphoreTake(spiLock, SPI_LOCK_TIMEOUT) == pdTRUE) {   /* #17 */
            int len = snprintf(buf, sizeof buf,                               /* #8 */
                    "ADC=%u total=%" PRIu32 "\r\n",
                    (unsigned)msg.value, (unsigned)msg.index);               /* #14 */
            if (len > 0) {
                SPI_Write(buf, (len < (int)sizeof buf) ? len : (int)sizeof buf - 1);
            }
            xSemaphoreGive(spiLock);
        } else {
            /* SPI owner unresponsive: report, don't deadlock */
        }
    }
}

int main(void)
{
    /* #18: all implemented bits are preemption bits */
    NVIC_SetPriorityGrouping(0u);   /* device/CMSIS specific: 4 preempt, 0 sub */

    /* #9: real mutex with priority inheritance */
    spiLock = xSemaphoreCreateMutex();
    /* #5: item size matches the sender/receiver type */
    adcQueue = xQueueCreate(ADC_QUEUE_LEN, sizeof(adc_msg_t));

    /* #11: fail loudly instead of dereferencing NULL in an ISR */
    configASSERT(spiLock != NULL);
    configASSERT(adcQueue != NULL);

    /* #3/#4: priority numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY,
       expressed in platform (shifted) units */
    NVIC_SetPriority(ADC_IRQn,
        (configMAX_SYSCALL_INTERRUPT_PRIORITY >> (8u - portNVIC_PRIO_BITS))
        & 0xFFu);   /* or define configMAX_... already shifted and pass it directly */
    NVIC_ClearPendingIRQ(ADC_IRQn);   /* #16 */
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", PROC_TASK_STACK, NULL, 2, NULL) == pdPASS);

    vTaskStartScheduler();
    for (;;) { /* only reached if the heap couldn't fit the idle task */ }
}
```

---

## `FreeRTOSConfig.h` checklist that makes the fixes stick

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY   <platform value >= 5>  /* #3/#4 */
#define configKERNEL_INTERRUPT_PRIORITY        <lowest urgency>       /* #18   */
#define configCHECK_FOR_STACK_OVERFLOW         2                      /* #7    */
#define configUSE_MUTEXES                      1                      /* #9    */
#define configASSERT(x)                        if(!(x)) vAssert(__FILE__,__LINE__)
#define configTOTAL_HEAP_SIZE                  <verified size>        /* #11   */
#define configUSE_TIME_SLICING                 1
```

Also implement `vApplicationStackOverflowHook()`, `vApplicationMallocFailedHook()` and `vApplicationIdleHook()` if you use `configUSE_IDLE_HOOK`.

## How to verify each fix

* **#1–#4:** `configASSERT` on → the port's `vPortValidateInterruptPriority()` fires if any ISR priority is wrong; add a static check `configASSERT(configMAX_SYSCALL_INTERRUPT_PRIORITY >= (5 << (8 - portNVIC_PRIO_BITS)))`.
* **#5/#13:** log `dropCount` and `overrunCount`; if `total` is contiguous from 1..N with no gaps, the pipeline is consistent.
* **#6:** measure IRQ frequency with a GPIO toggle + scope, or `uxTaskGetNumberOfStates`/CPU‑load hook — should not be 100%.
* **#7:** `uxTaskGetStackHighWaterMark(ProcessTaskHandle)` after soak test, plus overflow hook enabled.
* **#9:** run a stress test with a medium‑priority CPU‑hog task and confirm the SPI lock holder still completes (no inversion).