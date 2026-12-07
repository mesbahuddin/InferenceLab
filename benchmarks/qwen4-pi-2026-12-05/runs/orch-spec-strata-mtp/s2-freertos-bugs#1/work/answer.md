# FreeRTOS Code Review — Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

Assumptions (typical for a Cortex-M4 FreeRTOS port): CMSIS `NVIC_SetPriority()` takes a *logical* priority (0 … 2^`__NVIC_PRIO_BITS`−1) and left-shifts it into the 8-bit priority field itself; with 4 implemented priority bits (`__NVIC_PRIO_BITS = 4`, typical Cortex-M4), logical priority `n` is stored as `n << 4`. `configMAX_SYSCALL_INTERRUPT_PRIORITY` in `FreeRTOSConfig.h` must be the *raw/shifted* hardware value, e.g. `(5U << (8U - configPRIO_BITS))`. Lower number = higher (more urgent) priority on Cortex-M.

---

## Bug 1 — `xQueueSend()` (a task/blocking API) called from an ISR with `portMAX_DELAY`

**Code:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Severity:** critical

**Failure mode:** `xQueueSend()` must never be called from an interrupt. With `configASSERT` enabled, queue.c asserts immediately ("cannot be called from an ISR"). Without asserts it is undefined behavior: as long as the queue has room the call *appears* to work, but the moment the 16-deep queue fills, the blocking path runs in interrupt context — it puts the *interrupted* task on the blocked list with `portMAX_DELAY` and leaves the scheduler in an inconsistent state while that task's context is still executing inside the ISR. The task then never wakes again (there is no timeout source, and ISR-side unblocking of a task blocked from an illegal context is not supported): `ProcessTask` deadlocks permanently, sample flow stops, and blocked/ready list structures can be corrupted.

**Fix:** use the `FromISR` variant, never block in an ISR, and handle a full queue (drop the sample):
```c
void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;   /* reading DR also clears the EOC flag */
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
        /* Queue full: discard this sample (or record an overrun counter). */
    }
    /* yield request handled in Bug 2's fix below */
}
```

---

## Bug 2 — No `portYIELD_FROM_ISR()` after sending to the queue from the ISR

**Code:**
```c
    xQueueSend(adcQueue, &val, portMAX_DELAY);
    sampleCount++;
}
```
(no context-switch request anywhere in `ADC_IRQHandler`)

**Severity:** major

**Failure mode:** if `ProcessTask` (a higher-priority task than whatever the ADC ISR interrupted) is blocked on the queue, the ISR's `xQueueSendFromISR` unblocks it and sets `pxHigherPriorityTaskWoken`, but without `portYIELD_FROM_ISR()` no PendSV is pended. The lower-priority interrupted task keeps running until the next SysTick or other preemption point, adding up to a full tick of avoidable latency for every sample — a real-time correctness violation of the FreeRTOS ISR API contract.

**Fix:** capture the woken flag and request the yield at the end of the ISR:
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## Bug 3 — ADC ISR set to NVIC priority 0, i.e. *above* `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Code:**
```c
    NVIC_SetPriority(ADC_IRQn, 0);
```

**Severity:** critical

**Failure mode:** on Cortex-M, a *smaller* number is a *higher* priority. FreeRTOS critical sections raise BASEPRI to `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5), which masks only interrupts with priority number ≥ 5. An ISR at priority 0 is numerically below 5, so it is **not masked** and can fire in the middle of kernel critical sections (queue list updates, ready-list manipulation, `vTaskStartScheduler` internals). It then calls kernel APIs concurrently with the kernel → corrupted list structures, double adds, lost tasks, hard faults. With `configASSERT` enabled, the Cortex-M port's interrupt-priority validation (`vPortValidateInterruptPriority`) trips an assert on the first kernel call from this ISR ("kernel-aware ISR with priority above configMAX_SYSCALL_INTERRUPT_PRIORITY").

There is also a value-semantics trap here: `NVIC_SetPriority()` expects the *logical* priority (it shifts it by `8 - __NVIC_PRIO_BITS` itself), while `configMAX_SYSCALL_INTERRUPT_PRIORITY` in `FreeRTOSConfig.h` must be the *raw shifted* value, e.g. `(5U << (8U - configPRIO_BITS))` = `0x50` with 4 priority bits. Passing bare `5` directly to the register (bypassing CMSIS) would leave bits [7:4] = 0, i.e. priority 0 again. The correct macro to hand to `NVIC_SetPriority()` is `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (the unshifted 5).

**Fix:**
```c
/* FreeRTOSConfig.h:
 *   #define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5U
 *   #define configMAX_SYSCALL_INTERRUPT_PRIORITY (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8U - configPRIO_BITS))
 */
/* Logical priority 5 → register value 0x50 with 4 implemented priority bits: */
NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
```
The ISR priority must be numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5…15 here) for any kernel API to be callable from it.

---

## Bug 4 — Queue item size (`uint32_t`) does not match the data actually sent/received (`uint16_t`)

**Code:**
```c
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
...
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);      /* ISR copies 4 bytes from a 2-byte object */
...
    uint16_t v;
    xQueueReceive(adcQueue, &v, portMAX_DELAY)      /* task copies 4 bytes into a 2-byte object */
```

**Severity:** critical

**Failure mode:** the queue copies `sizeof(uint32_t)` = 4 bytes per item in both directions. In `ProcessTask`, `xQueueReceive` writes 4 bytes into the 2-byte stack object `v`, corrupting the 2 bytes of `ProcessTask`'s stack frame that follow it (padding/`buf`/saved registers) on every single sample — silent stack corruption. Symmetrically, the ISR's send reads 2 bytes past `val` and stores garbage in the high half of each queued word. This is memory corruption that manifests as random misbehave or hard faults.

**Fix:** create the queue with the size of the type actually transferred (and keep send/receive types identical):
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

---

## Bug 5 — Binary semaphore starts *empty*, but is used as a lock that is taken before it is ever given

**Code:**
```c
    spiLock  = xSemaphoreCreateBinary();
...
    xSemaphoreTake(spiLock, portMAX_DELAY);   /* first statement that touches the lock */
```

**Severity:** critical

**Failure mode:** `xSemaphoreCreateBinary()` creates the semaphore in the **not-available** (empty) state, unlike a mutex which starts available. Nobody ever gives it, so the very first `xSemaphoreTake(spiLock, portMAX_DELAY)` blocks forever: `ProcessTask` deadlocks after receiving the first ADC sample and never calls `SPI_Write` again (not even once). The system appears to run but produces no output. (Secondary issue: a binary semaphore has no priority inheritance, so it is the wrong primitive for a mutual-exclusion lock in the first place.)

**Fix:** use a mutex for mutual exclusion (it starts available and has priority inheritance); if a binary semaphore were kept, it must be given once after creation:
```c
/* Preferred: */
spiLock = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);

/* Alternative if a binary semaphore is required: */
spiLock = xSemaphoreCreateBinary();
configASSERT(spiLock != NULL);
xSemaphoreGive(spiLock);   /* make it available for the first taker */
```
(Note: a mutex must never be taken/given from an ISR — here only the task uses it, so it is safe.)

---

## Bug 6 — Interrupt enabled before the task exists and before the scheduler is started (ordering in `main`)

**Code:**
```c
int main(void) {
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
    NVIC_SetPriority(ADC_IRQn, 0);
    NVIC_EnableIRQ(ADC_IRQn);          /* IRQ can fire right here */
    xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
    vTaskStartScheduler();
```

**Severity:** major

**Failure mode:** `NVIC_EnableIRQ()` is called before `ProcessTask` is created and before `vTaskStartScheduler()`. If the ADC peripheral is already converting or an EOC/interrupt flag is already pending, the ISR fires the instant the IRQ is enabled: at priority 0 (Bug 3) it preempts `xTaskCreate`/`vTaskStartScheduler` in the middle of their internal work, racing with kernel initialization, and calls into the queue/kernel before the scheduler is running. Even with a correct priority, samples posted before the consumer task exists sit in the queue by accident of ordering rather than by design.

**Fix:** create all kernel objects and the task first, then clear any pending flag and enable the interrupt as the very last step before starting the scheduler (or enable it from a task once the scheduler is running):
```c
    /* ... create spiLock, adcQueue, ProcessTask ... */
    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_ClearPendingIRQ(ADC_IRQn);    /* discard any stale EOC/flag */
    NVIC_EnableIRQ(ADC_IRQn);          /* enable only when everything is ready */
    vTaskStartScheduler();
```

---

## Bug 7 — `sampleCount` shared between ISR and task without `volatile` / synchronized access

**Code:**
```c
static uint32_t sampleCount;      /* written by ADC ISR, read by ProcessTask */
...
    sampleCount++;                /* ISR */
...
    sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);   /* task */
```

**Severity:** minor

**Failure mode:** shared ISR/task data that is not `volatile` is technically undefined behavior (the compiler may cache or reorder the access), and the task reads it with no synchronization: on Cortex-M4 an aligned 32-bit load happens to be atomic so there is no tearing, but the printed value can be stale/inconsistent with the sample just dequeued (in the original code the ISR even increments *after* posting the item, so the count can lag by one or more samples). If the variable were ever accessed non-atomically or on a narrower type, a lost-update race would result.

**Fix:** declare it `volatile`, increment it before posting the sample, and snapshot it inside a critical section when printing:
```c
static volatile uint32_t sampleCount;

/* ISR: increment first, then post */
sampleCount++;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);

/* Task: */
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", (unsigned int)v, (unsigned long)total);
```

---

## Bug 8 — Task stack of 64 words is far too small for what `ProcessTask` uses (`sprintf` + `buf[64]` + calls)

**Code:**
```c
    xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Severity:** critical

**Failure mode:** `xTaskCreate`'s stack depth is in *words* (32-bit), so 64 words = 256 bytes. `ProcessTask` alone needs: `buf[64]` (16 words), `v` and locals, the exception context saved by PendSV/first entry (R0–R3, R12, LR, PC, xPSR ≈ 8 words, more with FPU), the `SPI_Write` call frame, and — worst — `sprintf`, whose stdio implementation (vsnprintf path) routinely consumes tens of words. 64 words will overflow on the first iteration, corrupting adjacent memory (idle-task stack / heap / TCBs) → hard fault, or the stack-overflow hook if enabled.

**Fix:** size the stack realistically, enable overflow checking, and verify with `uxTaskGetStackHighWaterMark()`:
```c
/* FreeRTOSConfig.h: #define configCHECK_FOR_STACK_OVERFLOW 2 */
if (xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) != pdPASS) {
    /* allocation failed — enter a safe state */
}
```

---

## Bug 9 — Unbounded `sprintf` into a fixed buffer

**Code:**
```c
    char buf[64];
...
    sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Severity:** minor

**Failure mode:** with the current format the longest output (~30 chars) fits in 64, so it does not overflow *today* — but `sprintf` has no bound: any future format/width change (or a wider type) silently overflows `buf` and corrupts the stack. Unbounded string formatting into fixed buffers is a buffer-safety defect by definition.

**Fix:** use `snprintf` with the buffer size (and bounds-check the result before use):
```c
int len = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                   (unsigned int)v, (unsigned long)total);
if (len > 0) {
    SPI_Write(buf, (size_t)len);
}
```

---

## Bug 10 — printf format specifiers do not match the argument types

**Code:**
```c
    sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Severity:** minor

**Failure mode:** `v` is `uint16_t`, which undergoes default promotion to `int`; passing an `int` to `%u` (which expects `unsigned int`) is a type mismatch — undefined behavior per C (benign for non-negative values, but still wrong). `sampleCount` is `uint32_t` and `%lu` expects `unsigned long`: this happens to match on arm-none-eabi (where `uint32_t` is `unsigned long`), but is not portable — on toolchains where `uint32_t` is `unsigned int`, `%lu` reads the wrong width/type and prints garbage or consumes arguments incorrectly.

**Fix:** cast the arguments to exactly the specifier types (or use `PRIu16`/`PRIu32` from `<inttypes.h>`):
```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
         (unsigned int)v, (unsigned long)sampleCount);
```

---

## Bug 11 — Return values / handles of creating APIs are never checked

**Code:**
```c
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
...
    xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Severity:** major

**Failure mode:** `xSemaphoreCreateBinary()`, `xQueueCreate()` and `xTaskCreate()` can fail and return `NULL` / a non-`pdPASS` error (heap exhaustion at startup is a real condition on small MCUs). The code never checks. A `NULL` `adcQueue` or `spiLock` is then dereferenced inside the queue/semaphore code (e.g. `pxQueue->xQueueLock` / list operations on a null handle) → hard fault; a failed `xTaskCreate` means the scheduler starts with no consumer, and with no idle-task headroom `vTaskStartScheduler` itself may fail and return.

**Fix:** check every creation result and fail safely:
```c
spiLock = xSemaphoreCreateMutex();
if (spiLock == NULL) { for (;;) { } }          /* or reset / safe state */

adcQueue = xQueueCreate(16, sizeof(uint16_t));
if (adcQueue == NULL) { for (;;) { } }

if (xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) != pdPASS) {
    for (;;) { }
}
```

---

## Not bugs (checked, clean)

- `for (;;);` after `vTaskStartScheduler()` — correct; the scheduler should never return, and the loop is a safety net.
- `xSemaphoreTake`/`xSemaphoreGive` with `portMAX_DELAY` from task context — legal.
- `if (xQueueReceive(...) == pdTRUE)` — fine (never times out with `portMAX_DELAY`, but harmless).

---

# Corrected Program

```c
/*
 * FreeRTOSConfig.h requirements for this program:
 *   #define configPRIO_BITS 4U                        (typical Cortex-M4)
 *   #define configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY 5U
 *   #define configMAX_SYSCALL_INTERRUPT_PRIORITY \
 *       (configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY << (8U - configPRIO_BITS))
 *   #define configCHECK_FOR_STACK_OVERFLOW 2U
 */
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;   /* written by ISR, read by task */

/* Provided by the SPI driver. */
extern void SPI_Write(const char *data, size_t len);

void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;              /* reading DR clears EOC */
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    sampleCount++;                                  /* count before posting */

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
        /* Queue full: drop this sample (overrun policy). */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);   /* yield if we unblocked a task */
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];

    (void)arg;

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            int len;

            xSemaphoreTake(spiLock, portMAX_DELAY); /* SPI bus is a shared resource */

            taskENTER_CRITICAL();
            total = sampleCount;                    /* consistent snapshot */
            taskEXIT_CRITICAL();

            len = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                           (unsigned int)v, (unsigned long)total);
            if (len > 0) {
                SPI_Write(buf, (size_t)len);
            }

            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    /* Mutex: starts available, has priority inheritance. (A binary semaphore
     * would additionally need an initial xSemaphoreGive() after creation.) */
    spiLock = xSemaphoreCreateMutex();
    if (spiLock == NULL) {
        for (;;) { }                                /* allocation failed: safe state */
    }

    /* Queue item size must match the type sent/received (uint16_t). */
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    if (adcQueue == NULL) {
        for (;;) { }
    }

    /* Generous stack: buf[64] + snprintf/SPI_Write frames + context save. */
    if (xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) != pdPASS) {
        for (;;) { }
    }

    /* Kernel-aware ISR priority: numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY.
     * CMSIS NVIC_SetPriority() takes the logical value (5) and shifts it into the
     * register itself (0x50 with 4 implemented priority bits). */
    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_ClearPendingIRQ(ADC_IRQn);                 /* drop any stale flag */
    NVIC_EnableIRQ(ADC_IRQn);                       /* enable last, after all setup */

    vTaskStartScheduler();                          /* never returns */

    for (;;) { }                                    /* safety net */
}
```

### Summary of fixes
1. ISR uses `xQueueSendFromISR` instead of blocking `xQueueSend` (no blocking in ISRs).
2. `portYIELD_FROM_ISR()` requested when the send unblocks a higher-priority task.
3. ADC interrupt priority set to `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY` (5), i.e. numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`, instead of 0.
4. Queue created with `sizeof(uint16_t)` to match the data actually transferred.
5. Mutex (or binary semaphore + initial give) so the lock starts available — no first-take deadlock.
6. Interrupt enabled only after all objects/task exist, just before `vTaskStartScheduler()`, with pending flag cleared.
7. `sampleCount` is `volatile`, incremented before posting, and snapshotted under a critical section.
8. Task stack raised to 512 words with `configCHECK_FOR_STACK_OVERFLOW = 2`.
9. `snprintf` with bounded length instead of `sprintf`.
10. Format specifiers matched by explicit casts (`(unsigned int)`, `(unsigned long)`).
11. All handle/creation results checked with safe failure behavior.