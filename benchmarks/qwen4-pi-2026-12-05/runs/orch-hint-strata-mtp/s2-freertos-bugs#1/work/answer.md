# FreeRTOS Bug Report — ADC sample transmitter (Cortex-M4)

Configuration assumed: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, and on Cortex-M
**lower numeric priority value = higher urgency**, so NVIC priority `0` is *more* urgent
than (above) the maximum syscall priority `5`.

I count **9 distinct bugs** (plus a few minor/cosmetic issues). They are listed in
roughly decreasing order of severity.

---

## Bug 1 — Blocking `FromISR`-unsafe call inside the ISR: `xQueueSend(..., portMAX_DELAY)`

**Lines:**

```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);   // <-- bug
```

**Failure mode:**
`xQueueSend()` is the *task* version of the API. It may block and, if it blocks or even
just checks its arguments, it runs code that touches scheduler state and (with
`portMAX_DELAY`) waits "forever". Blocking from an interrupt service routine is illegal:

- If the queue is full, the ISR blocks forever — the scheduler is never re-entered and
  the whole system deadlocks inside the interrupt.
- Even when it doesn't block, `xQueueSend` is not ISR-safe (it uses `taskENTER_CRITICAL`
  semantics that assume task context, and can attempt to block/switch), so it corrupts
  kernel state or trips `configASSERT`.

**Fix:** use the `FromISR` variant with a **zero** block time and an explicit
"higher priority task woken" flag, then request a yield from the ISR:

```c
void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;
    (void)xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    ...
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

With a zero timeout `xQueueSendFromISR` never blocks; if the queue is full the sample is
dropped, which is the correct behavior for an ISR (a new ADC sample would overwrite the
oldest one anyway).

---

## Bug 2 — No context-switch request from the ISR

**Lines:** `ADC_IRQHandler` (the whole function; there is no `portYIELD_FROM_ISR`).

**Failure mode:**
Even after switching to `xQueueSendFromISR` (Bug 1), if `ProcessTask` (priority 2) was
blocked on the queue and is woken by the ISR, no yield is requested. `ProcessTask` is
higher priority than the task that was interrupted (e.g. the idle task, priority 0), so it
should run immediately on ISR exit. On Cortex-M the PendSV is only triggered by
`portYIELD_FROM_ISR`/`portEND_SWITCHING_ISR` — without it, `ProcessTask` doesn't run until
the next tick or some other scheduling event, adding up to one tick of latency and, worse,
breaking the "woken task preempts immediately" contract.

**Fix:** request the switch at the end of the ISR (shown in Bug 1's fix):

```c
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## Bug 3 — ADC interrupt priority `0` is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Lines:**

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:**
On Cortex-M, a *lower* number is *more* urgent. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`
means: FreeRTOS kernel API calls (including `xQueueSendFromISR`) are only safe from
interrupts whose NVIC priority number is **>= 5** (numerically equal or higher, i.e. less
urgent). Priority `0` is more urgent than the kernel's critical-section masking level, so
when `xQueueSendFromISR` (or even the assert checks inside it) runs at priority 0, a
scheduler critical section started by a task at priority >= 5 cannot mask it. The ISR can
preempt the middle of a kernel data-structure update → queue/kernel corruption. With
`configASSERT` enabled, FreeRTOS asserts in `APIAssertIfValidInterruptPriority`.

**Fix:** set the ADC interrupt to a priority at or below (numerically >=) the syscall
limit:

```c
NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```

Note: CMSIS `NVIC_SetPriority()` takes the **unshifted** (library) priority value and
performs the shift into the implemented priority bits itself, so you pass the unshifted
value — `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. `5`), or any number 5..15 on a
4-bit-priority Cortex-M4. Do **not** pass `configMAX_SYSCALL_INTERRUPT_PRIORITY` (the
shifted value) to `NVIC_SetPriority()`; that shifted form is what the hardware uses in
BASEPRI, and passing it would write the wrong bits and set a far-too-urgent priority.

---

## Bug 4 — Queue item size does not match the data type

**Lines:**

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue items are 4 bytes
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, portMAX_DELAY);       // sends a 2-byte object
...
uint16_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY)       // receives into a 2-byte object
```

**Failure mode:**
Two-way mismatch:

1. **Send side:** `xQueueSend` copies `uxQueueMessageSize` (4) bytes from `&val`, but `val`
   is a 2-byte stack object — 2 bytes of adjacent stack are copied into the queue as garbage
   in the upper half-word.
2. **Receive side (the killer):** the task copies 4 bytes from the queue into `uint16_t v`
   — a **stack buffer overflow** that clobbers 2 bytes of `ProcessTask`'s stack frame
   (likely `v`'s neighbor: `buf`, a saved register, or the return address), producing
   nondeterministic corruption.

`configASSERT` in many ports catches this at the first send/receive, but on a release build
it silently corrupts memory.

**Fix:** make the queue item size match the actual object type:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

Now the send copies exactly 2 bytes and the receive writes exactly 2 bytes into `v`.

---

## Bug 5 — Binary semaphore starts "taken": `ProcessTask` deadlocks on the first sample

**Lines:**

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);   // blocks forever
```

**Failure mode:**
A binary semaphore created by `xSemaphoreCreateBinary()` is initially in the **empty
(taken)** state, and nothing in the program ever gives it. The first ADC sample arrives,
`ProcessTask` dequeues it and then blocks forever in `xSemaphoreTake(spiLock,
portMAX_DELAY)`. No other task gives the semaphore, so SPI transmission never happens —
the system "works" for one sample and then hangs, and after the first block the queue
fills up and all further ISR sends fail too.

**Fix:** since `spiLock` is used as a mutual-exclusion lock, create it with
`xSemaphoreCreateMutex()`. A FreeRTOS mutex gives **priority inheritance** (avoiding
priority inversion when several tasks share the SPI bus) and is created already
"available", so the first `xSemaphoreTake()` succeeds:

```c
spiLock = xSemaphoreCreateMutex();   /* priority-inheriting, available immediately */
```

Alternatives (functional, but they lack priority inheritance and so are inferior for a
lock): a counting semaphore initialized to 1, or keeping the binary semaphore and giving
it once after creation:

```c
spiLock = xSemaphoreCreateCounting(1, 1);   /* available immediately */
```

```c
spiLock = xSemaphoreCreateBinary();
configASSERT(spiLock != NULL);
xSemaphoreGive(spiLock);   /* now available */
```

---

## Bug 6 — `sampleCount` shared between ISR and task without `volatile` / protection

**Lines:**

```c
static uint32_t sampleCount;   /* not volatile */
...
sampleCount++;                       /* ISR writes */
...
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);   /* task reads */
```

**Failure mode:**
`sampleCount` is written only by the ISR and read only by the task, but it is **not
`volatile`**. `ProcessTask` runs in an infinite loop whose only blocking point is *after*
the read; a sufficiently clever optimizer can cache `sampleCount` in a register across
iterations (the compiler cannot see that the ISR modifies it), so `total=` may never
update or update erratically. Additionally the read is technically unprotected: strictly
speaking the C standard calls this a data race. However, on Cortex-M4 an aligned 32-bit
read compiles to a single `LDR` instruction, so the hardware access itself is atomic —
`volatile` is the essential fix, and the critical section below is optional (belt-and-
braces / portability hygiene), not strictly required.

**Fix:**

```c
static volatile uint32_t sampleCount;
```

and read it atomically with respect to the ISR in the task:

```c
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%" PRIu32 "\r\n", v, total);
```

(At minimum `volatile` is mandatory; the critical-section snapshot is optional
belt-and-braces — an aligned 32-bit `LDR` on Cortex-M4 is already a single atomic access.)

---

## Bug 7 — Task stack far too small (64 words) for `ProcessTask` + `sprintf`

**Lines:**

```c
void ProcessTask(void *arg) {
    uint16_t v; char buf[64];          /* 64 bytes = 16 words of locals alone */
    ...
    sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
...
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:**
`usStackDepth` is in *words* (4 bytes each on Cortex-M), so 64 words = 256 bytes.
`buf[64]` alone consumes 16 words; add saved registers, the `sprintf` call frame
(`vsnprintf` internals on newlib/picolibc routinely need 100+ bytes), FreeRTOS context
storage, and the interrupt nesting stack if the task is interrupted while a deeper
function is active — 256 bytes is easily exhausted. Result: silent stack overflow that
corrupts the adjacent TCB/task memory (often the next task or the heap metadata),
producing crashes or "works most of the time" misbehavior. Note also there is no idle
task stack concern here because the task itself will overflow first.

**Fix:** use a realistic stack (and verify with `uxTaskGetStackHighWaterMark`):

```c
xTaskCreate(ProcessTask, "proc", 256 /* words = 1 KiB */, NULL, 2, &xProcessTaskHandle);
configASSERT(xProcessTaskHandle != NULL);
```

(If the port enables `configCHECK_FOR_STACK_OVERFLOW`, consider method 2 as well.)

---

## Bug 8 — Return values of creation calls are never checked

**Lines:**

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
...
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
vTaskStartScheduler();
```

**Failure mode:**
All three calls return `NULL` on allocation failure (dynamic heap exhausted). With
`spiLock == NULL` or `adcQueue == NULL`, the ISR/task API calls dereference a null handle →
hard fault (or `configASSERT` failure in a debug build). If `xTaskCreate` fails, there is
no task at all; `vTaskStartScheduler()` then runs only the idle task (or, if the idle task
also cannot be created due to no heap, **returns**, falling through to the `for(;;)` trap
with the scheduler never started). The current code neither detects nor reports any of
these.

**Fix:** check every handle:

```c
if (spiLock == NULL || adcQueue == NULL || xProcessTaskHandle == NULL) {
    /* fatal init error: blink LED, loop, or reset */
    for (;;) { }
}
```

---

## Bug 9 — Missing `#include`s and non-portable format specifiers

**Lines:** whole file; specifically

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

and the absence of any `#include` lines in the snippet.

**Failure mode:**

- The program as shown will not compile/link: it needs `#include "FreeRTOS.h"`,
  `"task.h"`, `"queue.h"`, `"semphr.h"`, `<stdio.h>` (for `sprintf`), `<string.h>` (for
  `strlen`), plus the device header defining `ADC1->DR` and `ADC_IRQn`.
- `%u` for `v` (`uint16_t` promoted to `int`) and `%lu` for `sampleCount`
  (`uint32_t`, which is `unsigned long` on arm-none-eabi, so it happens to work there)
  are not portable. `strlen(buf)` after `sprintf` is redundant — `sprintf` returns the
  length.

**Fix:** add the includes, use `PRIu16`/`PRIu32` from `<inttypes.h>`, and use the return
value of `sprintf`:

```c
#include <inttypes.h>
int len = sprintf(buf, "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, total);
SPI_Write(buf, (size_t)len);
```

---

## Minor observations (not counted as bugs)

- `SPI_Write` is assumed non-blocking or interrupt-driven; if it blocked, holding
  `spiLock` with `portMAX_DELAY` would be fine only if `SPI_Write` never needs the
  scheduler — worth verifying, but nothing in the snippet proves otherwise.
- Dropping ADC samples when the 16-deep queue is full is acceptable; consider
  `xQueueOverwrite`-style behavior only if you instead use a 1-deep queue.
- The trailing `for(;;)` after `vTaskStartScheduler()` is correct defensive practice
  (the scheduler should never return except on idle-task creation failure), so that part
  is fine.

---

# Complete corrected program

```c
#include <stdio.h>
#include <string.h>
#include <inttypes.h>

#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include "device_header.h"   /* ADC1->DR, ADC_IRQn, SPI_Write prototype */

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static TaskHandle_t       xProcessTaskHandle;
static volatile uint32_t  sampleCount;   /* volatile: written in ISR, read in task */

void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* ISR-safe send with zero block time; samples are dropped if the queue is full */
    (void)xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);

    sampleCount++;

    /* Request a context switch if we unblocked a higher-priority task */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    (void)arg;
    uint16_t v;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);

            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;          /* atomic snapshot of ISR-owned counter */
            taskEXIT_CRITICAL();

            int len = sprintf(buf, "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, total);
            SPI_Write(buf, (size_t)len); /* sprintf's return value: no strlen needed */

            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    /* Mutual-exclusion lock: mutex = priority inheritance, available immediately */
    spiLock = xSemaphoreCreateMutex();

    /* Queue item size MUST match the item type actually sent/received (uint16_t) */
    adcQueue = xQueueCreate(16, sizeof(uint16_t));

    /* Task: 256 words = 1 KiB stack (buf[64] + sprintf need far more than 64 words) */
    BaseType_t xCreated = xTaskCreate(ProcessTask, "proc", 256, NULL, 2,
                                      &xProcessTaskHandle);

    /* Check all creation results before use */
    if (spiLock == NULL || adcQueue == NULL || xCreated != pdPASS) {
        for (;;) { /* init failed: halt / blink error code / system reset */ }
    }

    /*
     * ADC interrupt priority must be numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY
     * (i.e. NOT more urgent than 5), or kernel calls from the ISR are unsafe.
     */
    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_EnableIRQ(ADC_IRQn);

    vTaskStartScheduler();

    /* Scheduler should never return (idle task exists); trap if it does */
    for (;;) { }
}
```

### Summary table

| # | Bug | Symptom | Fix |
|---|-----|---------|-----|
| 1 | `xQueueSend(..., portMAX_DELAY)` in ISR | deadlock / kernel corruption | `xQueueSendFromISR(q, &val, &woken)` (never blocks) |
| 2 | No `portYIELD_FROM_ISR` | delayed preemption of woken task | `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` |
| 3 | `NVIC_SetPriority(ADC_IRQn, 0)` (< 5 = too urgent) | ISR preempts kernel critical sections | priority >= `configMAX_SYSCALL_INTERRUPT_PRIORITY` |
| 4 | Queue size `sizeof(uint32_t)` vs `uint16_t` data | stack overflow on receive, garbage on send | `xQueueCreate(16, sizeof(uint16_t))` |
| 5 | Binary semaphore never given | first `xSemaphoreTake` blocks forever | `xSemaphoreCreateMutex()` (priority inheritance, available immediately) |
| 6 | `sampleCount` not `volatile`, unprotected read | stale/cached values in task | `volatile` + critical-section snapshot |
| 7 | 64-word stack for `sprintf` + `buf[64]` | silent stack overflow | >= 256 words, check high-water mark |
| 8 | Creation return values ignored | NULL-handle faults on heap failure | assert/check every handle |
| 9 | Missing includes, non-portable `%u`/`%lu`, redundant `strlen` | won't compile / UB on other targets | includes + `PRIu16`/`PRIu32` + use `sprintf` return |