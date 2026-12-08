# FreeRTOS / Cortex-M4 bug review

`configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means: *only* interrupts whose NVIC
priority value is **numerically >= 5** (numerically lower priority, i.e. "logically
at or below" the max-syscall level) may call `FromISR` APIs. Priority `0` is the
*highest* possible priority and is above that ceiling.

Bugs are grouped from "will corrupt memory / hard-fault immediately" down to
"latent / quality" problems.

---

## Bug 1 — Blocking API called from an ISR

```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);   /* <-- from ISR */
```

**Failure mode.** `xQueueSend()` is the *task* version. It contains
`configASSERT(xTaskGetSchedulerState() != taskSCHEDULER_NOT_STARTED)`-style checks
and, more importantly, it can *block*: with a full queue it would put the
**interrupt's** context on a queue-list, and it unblocks a waiting task by
directly manipulating the ready lists / calling `vTaskPriorityDisinherit` and
possibly `taskYIELD` — none of which is safe outside a task. On a Cortex-M with
HEAP + list locks disabled this silently corrupts the ready lists / queue lists;
with `configASSERT` enabled it trips an assert. It also passes `portMAX_DELAY`
as the block time, which is meaningless (and illegal) in interrupt context.

**Fix.** Use the `FromISR` variant, block time `0`, capture the
"higher-priority task woken" flag, and yield from the ISR at the end:

```c
void ADC_IRQHandler(void) {
    uint16_t val;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    val = (uint16_t)ADC1->DR;              /* reading DR also clears EOC */
    ADC1->SR = 0;                          /* clear EOC/flag if DR-read does not */

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
        overrunCount++;                    /* queue full: count the loss */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

---

## Bug 2 — ADC interrupt priority (0) is above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode.** Even after switching to `xQueueSendFromISR`, calling *any*
FreeRTOS API from an interrupt at priority 0 is illegal. `FromISR` functions
temporarily raise `BASEPRI` to `configMAX_SYSCALL_INTERRUPT_PRIORITY` so that
equal/lower-priority interrupts cannot corrupt the kernel data structures —
but an interrupt already running at priority 0 is **not** masked by that, so it
can preempt the kernel mid-update. Worse, `vPortValidateInterruptPriority()`
(the `configASSERT` inside every API call) will fire, and on a real part the
kernel lockout simply doesn't work for this IRQ. This is the classic
"assert in `xQueueSemaphoreTake` / corrupted list pointers" bug.

**Fix.** Set the ADC IRQ to a priority at or below the ceiling (numerically
>= 5). Also verify the NVIC priority-group leaves >= 3 bits of *preemption*
priority (`configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` /
`__NVIC_PRIO_BITS`), otherwise the encoding is wrong:

```c
#define ADC_INT_PRIORITY  5U            /* numerically >= configMAX_SYSCALL_... */
NVIC_SetPriority(ADC_IRQn, ADC_INT_PRIORITY);
NVIC_EnableIRQ(ADC_IRQn);
```

If the ADC genuinely needs 0-latency servicing, it must be moved entirely out
of the kernel's reach: set it to priority 0 (or 6/7 if it must call APIs),
never call FreeRTOS from it, and just push into a lock-free ring buffer / flag
for a task or a lower-priority ISR to consume.

---

## Bug 3 — Queue item size mismatch: created with 4 bytes, written/read as 2

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4-byte items */
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                 /* pushes a 2-byte object  */
xQueueReceive(adcQueue, &v, ...);                /* v is uint16_t           */
```

**Failure mode.** The queue copies `uxItemSize` bytes from `pvItemToQueue`, so
it copies **4 bytes out of a 2-byte stack object** (reads 2 bytes of adjacent
stack) and, on receive, copies 4 bytes into `&v`, a 2-byte local — a **2-byte
stack smash** in `ProcessTask` (and in the ISR's frame). It also mis-aligns the
queue's item indexing. This is undefined behaviour that will corrupt the
ProcessTask stack frame.

**Fix.** Make every item size consistent:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
/* ISR and task both pass uint16_t * */
```

(Or, better, standardise on a `uint32_t` everywhere so the queue is naturally
word-aligned and no partial-word copies occur.) Always `configASSERT`/check that
the create succeeded, see Bug 8.

---

## Bug 4 — Task stack of 64 words cannot hold a 64-byte buffer + `sprintf`

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
...
uint16_t v; char buf[64];      /* 64 bytes == 16 words on top of everything else */
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode.** Stack is in *words* (4 bytes) on Cortex-M, so 64 words = 256
bytes. `buf[64]` is 64 of those bytes before you count: the saved registers in
the context switch frame, the FreeRTOS TCB/stack watermark padding, the
`SPI_Write` call frame, and — critically — the `sprintf`/`vsnprintf` internals,
which alone commonly consume 100–200 bytes (the newlib printf family is heavy).
Result: stack overflow, which on this port corrupts the adjacent TCB or the
`xTaskCreate`-allocated heap block, producing random crashes or a corrupted
list. `configCHECK_FOR_STACK_OVERFLOW` may or may not catch it depending on the
method.

**Fix.** Size the task realistically and use `snprintf`:

```c
xTaskCreate(ProcessTask, "proc", configMINIMAL_STACK_SIZE * 4, NULL, 2, NULL);
/* >= 256 words; verify with uxTaskGetStackHighWaterMark() / vApplicationStackOverflowHook */
...
int n = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                 (unsigned)v, (unsigned long)sampleCount);
if (n > 0) { SPI_Write(buf, (size_t)n); }
```

Also enable `configCHECK_FOR_STACK_OVERFLOW = 2` and implement
`vApplicationStackOverflowHook()`.

---

## Bug 5 — `sampleCount` is shared ISR/task state with no `volatile` and no mutual exclusion

```c
static uint32_t sampleCount;      /* not volatile */
...
sampleCount++;                    /* ISR */
sprintf(buf, "... total=%lu\r\n", v, sampleCount);  /* task */
```

**Failure mode.** Two problems:

1. Without `volatile`, the optimizer is allowed to cache `sampleCount` in a
   register/hoist the load across the `xQueueReceive` loop in `ProcessTask`, so
   the task may print a stale (or, if the loop got unrolled, a never-reloaded)
   value. There is also no compiler barrier telling it that the ISR modifies it.
2. The read in the task and the `++` in the ISR can interleave — but on Cortex-M
   an aligned 32-bit load/store is atomic, so the value itself doesn't tear;
   the real issue is the *non-atomic read-modify-write* is only ever done in the
   ISR, so the value is fine, but the **consistency** of `v` and `sampleCount`
   is not guaranteed. If a task ever also increments it, you need a critical
   section.

**Fix.** At minimum make it `volatile uint32_t`. If more than one context may
modify it, guard with a critical section, and take the snapshot under the same
guard so the value and the count agree:

```c
static volatile uint32_t sampleCount;

/* ISR: increment only here — safe, single writer */
sampleCount++;

/* task: atomic snapshot */
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
```

(If a task can also update it: do the `++` inside `taskENTER_CRITICAL()` /
`taskEXIT_CRITICAL()` too, never inside a `FromISR` context that is above the
syscall priority ceiling — see Bug 2.)

---

## Bug 6 — Binary semaphore used as a mutex: no priority inheritance → priority inversion

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
SPI_Write(buf, strlen(buf));
xSemaphoreGive(spiLock);
```

**Failure mode.** A binary semaphore is a signalling object, not a mutex:
`xSemaphoreGive` unblocks *whichever* task is waiting, it has **no owner** and
**no priority inheritance**. If a high-priority task holds SPI and a low-priority
task preempts it while the SPI bus is mid-transfer (e.g. a DMA/CS line left
asserted), any medium-priority task can run in between → classic **priority
inversion**, and an unbounded one because there is no inheritance to bound it.
Additionally, a *binary* semaphore can be given by a task that never took it
(release-by-non-owner), which lets a second task into the SPI bus while the
first is still transferring → **bus corruption**. `SPI_Write` presumably blocks
(returns only when the transfer/DMA completes), so this is the realistic case.

**Fix.** Use a mutex, which gives ownership + priority inheritance:

```c
spiLock = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);
...
if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
    int n = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", ...);
    SPI_Write(buf, n);
    xSemaphoreGive(spiLock);      /* must be given by the same task that took it */
}
```

Note: never take a mutex with `portMAX_DELAY` if the holder might be blocked on
something that requires *this* task; and if you ever need to give the mutex from
an ISR (you don't here), you'd need `xSemaphoreGiveFromISR` on a counting
semaphore, which a mutex does not support.

---

## Bug 7 — `SPI_Write(buf, strlen(buf))` instead of the formatted length

**Failure mode.** Two issues. (a) `strlen()` is O(n) and, more importantly, it
relies on a NUL terminator that `sprintf` supplies — but if the format is ever
changed to a `%.*s` / raw-binary payload, or if the buffer is filled with
`snprintf` truncation, you send the wrong length or read past the end. (b) If
`buf` were ever *not* NUL-terminated (e.g. someone "optimises" the code to use
`memcpy` into it), `strlen` walks off the end of the stack. Sending the length
that `snprintf` returned is both correct and one pass cheaper.

**Fix.**

```c
size_t len = (size_t)snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                              (unsigned)v, (unsigned long)total);
SPI_Write(buf, len);
```

Also make sure `SPI_Write` honours `len <= sizeof(buf)` and that its
`size_t`/`uint16_t` parameter can't truncate a `size_t` return value (narrowing
`int` -> `uint16_t` silently truncates lengths > 65535 — not reachable here, but
a real class of bug).

---

## Bug 8 — No return-value checking on any of the create calls

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
vTaskStartScheduler();
```

**Failure mode.** If `configSUPPORT_DYNAMIC_ALLOCATION` is off, or `configTOTAL_HEAP_SIZE`
is too small, these return `NULL` / `pdFAIL`. `xQueueSend(NULL, ...)` dereferences
a null pointer -> hard fault at the first ADC sample. `xTaskCreate` failing means
`vTaskStartScheduler()` starts with **no tasks**, the idle task runs forever, and
the `for(;;);` after it is dead code that hides the failure. This is a silent
"it boots and does nothing" bug.

**Fix.**

```c
if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) != pdPASS) {
    for (;;) { /* error LED / panic */ }
}
spiLock  = xSemaphoreCreateMutex();
adcQueue = xQueueCreate(16, sizeof(uint16_t));
configASSERT((spiLock != NULL) && (adcQueue != NULL));
if ((spiLock == NULL) || (adcQueue == NULL)) {
    vTaskEndScheduler();   /* or hang in a recoverable way */
}
```

Also: FreeRTOS objects **must** be created before `vTaskStartScheduler()`
(they are — good) but the handles must not be used before the scheduler runs.

---

## Bug 9 — `%lu` with a `uint32_t` and `%u` with a promoted `uint16_t`

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode.** `v` is `uint16_t`, promoted to `int` by the default argument
promotions; `%u` expects `unsigned int`. Same width, so it happens to work on
ARM, but it is technically UB and some lint/static analysers (and `-Wformat`)
flag it. `sampleCount` is `uint32_t`, which on this ABI is `unsigned long`
(32-bit) — but `%lu` is only correct if `uint32_t == unsigned long`; on a
platform where `uint32_t` is `unsigned int` (e.g. some 16-bit/other toolchains,
and it's a portability trap) you'd read the wrong va_arg. Use the `PRI*` macros
or explicit casts.

**Fix.**

```c
#include <inttypes.h>
snprintf(buf, sizeof(buf), "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, sampleCount);
/* or simply: */
snprintf(buf, sizeof(buf), "ADC=%u total=%u\r\n", (unsigned)v, (unsigned)sampleCount);
```

Also: prefer the FreeRTOS-safe `snprintf` over `sprintf`; `sprintf` with a
user-controlled width/precision is a classic overflow, and the newlib `%f`
variants will pull in megabytes unless you use `configRECORECURSION`/picolibc.

---

## Bug 10 — Queue overflow is silently ignored / samples are dropped

**Failure mode.** With a 16-deep queue and `portMAX_DELAY` from an ISR (Bug 1),
either the ISR blocks (illegal) or, once fixed to block time 0, samples are
dropped with **no counter and no notification**. The consumer does one SPI
transfer + `snprintf` per sample, which is slow relative to the ADC rate; overruns
are the expected steady state. The printed `total=` will then disagree with the
number of lines emitted, and you'll never know how much data you lost.

**Fix.** Check the `FromISR` return (see Bug 1), keep an `overrunCount` (also
`volatile`), and print/report it. Better: raise the ADC rate vs. consumer budget,
increase the queue depth, or have the ADC DMA into a double-buffered ring so the
ISR only handles a half/complete event.

---

## Bug 11 — `NVIC_SetPriority` before `NVIC_EnableIRQ` is fine, but the priority is never re-checked after `configASSERT`-less builds; and no default ISR handler

Minor/robustness, but worth calling out:

* There is no `configASSERT` definition shown; if `FreeRTOSConfig.h` doesn't
  define it as an infinite loop/breakpoint, all the kernel's sanity checks
  (including `vPortValidateInterruptPriority`, which is what would have caught
  Bug 2 for you) compile to nothing.
* No `vApplicationStackOverflowHook`, no `vApplicationMallocFailedHook`, no
  `configCHECK_FOR_STACK_OVERFLOW`.

**Fix.**

```c
#define configASSERT(x) if ((x) == 0) { taskDISABLE_INTERRUPTS(); for(;;); }
#define configCHECK_FOR_STACK_OVERFLOW 2
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) { for(;;); }
void vApplicationMallocFailedHook(void) { for(;;); }
```

---

## Bug 12 — `ADC1->DR` read is assumed to clear the interrupt flag; no flag/EOC handling shown

**Failure mode.** If the ADC's EOC/flag is not cleared by reading `DR` (varies by
vendor: STM32 clears it by a `SR` write or by reading `DR` depending on the
series/peripheral), the ISR re-enters immediately forever. The queue fills, the
`FromISR` send starts failing, and the system livelocks at the highest-priority
ADC interrupt with `ProcessTask` starving.

**Fix.** Explicitly clear the source flag and handle the "no data" case:

```c
if (ADC1->SR & ADC_SR_EOC) {
    val = (uint16_t)ADC1->DR;
    ADC1->SR = ~ADC_SR_EOC;      /* WCK1C-style clear as required by the part */
    ...
} else {
    overrunCount++;              /* spurious / already-consumed */
}
```

---

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` (blocking API) called from an ISR | Critical — kernel corruption |
| 2 | ADC IRQ priority 0 > `configMAX_SYSCALL_INTERRUPT_PRIORITY` 5 | Critical — assert / unsafe kernel access |
| 3 | Queue item size 4 vs. `uint16_t` payload | Critical — stack smash |
| 4 | Task stack 64 words with `buf[64]` + `sprintf` | Critical — stack overflow |
| 5 | `sampleCount` not `volatile`, unguarded shared state | High |
| 6 | Binary semaphore used as mutex (no priority inheritance / ownership) | High — priority inversion, bus corruption |
| 7 | `strlen(buf)` instead of the formatted length | Medium |
| 8 | No NULL/`pdFAIL` checks on create calls | Medium — silent boot failure / null deref |
| 9 | `%lu`/`%u` format vs. promoted argument types | Medium — UB / portability |
| 10 | Queue overflow silently drops samples | Medium |
| 11 | No `configASSERT` / stack-overflow / malloc-failed hooks | Medium |
| 12 | ADC interrupt flag not explicitly cleared | Medium — ISR livelock |

---

## Corrected code

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"
#include <stdio.h>
#include <string.h>

static QueueHandle_t    adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t overrunCount;

#define ADC_INT_PRIORITY  5U   /* numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
#define PROC_STACK_WORDS  256U

void ADC_IRQHandler(void)
{
    uint16_t val;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (ADC1->SR & ADC_SR_EOC) {
        val = (uint16_t)ADC1->DR;
        ADC1->SR = ~ADC_SR_EOC;                 /* clear the source flag */

        if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
            overrunCount++;                    /* queue full: sample lost */
        }
        sampleCount++;                         /* single writer: ISR only */
    } else {
        overrunCount++;
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];

    (void)arg;

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            int len;

            taskENTER_CRITICAL();
            total = sampleCount;
            taskEXIT_CRITICAL();

            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
                len = snprintf(buf, sizeof(buf),
                               "ADC=%u total=%u over=%u\r\n",
                               (unsigned)v, (unsigned)total,
                               (unsigned)overrunCount);
                if (len > 0) {
                    SPI_Write(buf, (size_t)len);
                }
                xSemaphoreGive(spiLock);       /* same task that took it */
            }
        }
    }
}

int main(void)
{
    spiLock  = xSemaphoreCreateMutex();        /* not a binary semaphore */
    adcQueue = xQueueCreate(16, sizeof(uint16_t));  /* matches uint16_t payload */

    configASSERT((spiLock != NULL) && (adcQueue != NULL));
    if ((spiLock == NULL) || (adcQueue == NULL)) {
        for (;;) { /* heap exhausted: report and halt */ }
    }

    NVIC_SetPriority(ADC_IRQn, ADC_INT_PRIORITY);
    NVIC_EnableIRQ(ADC_IRQn);

    if (xTaskCreate(ProcessTask, "proc", PROC_STACK_WORDS, NULL, 2, NULL) != pdPASS) {
        for (;;) { /* no tasks: report and halt */ }
    }

    vTaskStartScheduler();

    for (;;) { /* should never be reached */ }
}
```

Supporting `FreeRTOSConfig.h` requirements:

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY   5U
#define configASSERT(x)                        if ((x) == 0) { taskDISABLE_INTERRUPTS(); for (;;) {} }
#define configCHECK_FOR_STACK_OVERFLOW         2
#define configUSE_TRACE_FACILITY               1   /* optional, for debugging */
/* and implement vApplicationStackOverflowHook / vApplicationMallocFailedHook */
```