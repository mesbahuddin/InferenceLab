# FreeRTOS Bug Report — Cortex-M4 ADC/SPI example

Config assumed: `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, 32-bit `portSTACK_TYPE`, `uint32_t` for queue lengths.

---

## Bug 1 — Binary semaphore starts *empty*: the first `xSemaphoreTake(spiLock, portMAX_DELAY)` blocks forever

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);   /* very first take, in ProcessTask */
```

**Failure mode:** `xSemaphoreCreateBinary()` returns the semaphore in the **empty (not-available) state** — unlike a counting semaphore you must `Give` it once to make it "taken-able". So the very first `xSemaphoreTake(spiLock, portMAX_DELAY)` in `ProcessTask` blocks **forever**: there is no other code that ever gives the semaphore, so the task never receives a sample, never writes SPI, and the system appears dead after the first ADC sample sits in the queue. This is a pure functional deadlock of the normal execution path — it fails 100% of the time, even with no interrupts or contention at all.

**Fix:** Either give the semaphore once after creating it:

```c
spiLock = xSemaphoreCreateBinary();
configASSERT(spiLock != NULL);
xSemaphoreGive(spiLock);   /* make it initially available */
```

or — better, since it's being used as a lock — use `xSemaphoreCreateMutex()`, which starts in the unlocked (available) state (see Bug 9).

---

## Bug 2 — Non-ISR API call from an interrupt handler (`xQueueSend` in `ADC_IRQHandler`)

**Code:**
```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** `xQueueSend()` is *not* ISR-safe. It can block (the `portMAX_DELAY` makes it try to block when the queue is full) and it touches the scheduler. Called from an ISR it corrupts the queue/scheduler state or trips the `configASSERT( !( ( xTaskGetSchedulerState() == taskSCHEDULER_RUNNING ) && ... ) )` in `xQueueGenericSend()`. Worst case: silent heap/queue corruption or a hard fault, and `portMAX_DELAY` from ISR context is undefined (a blocked "task" here is the interrupted context).

**Fix:** Use the `FromISR` variant with a zero timeout and, if needed, yield:
```c
BaseType_t woken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) { /* queue full: drop sample */ }
if (woken != pdFALSE) portYIELD_FROM_ISR();
```

---

## Bug 3 — ISR runs at priority 0, above `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** On Cortex-M, a *numerically smaller* priority value means *higher* urgency, so 0 is the highest possible interrupt priority — above FreeRTOS's syscall threshold of 5. Even `xQueueSendFromISR()` is illegal at priority 0: the guard `configASSERT(xNVIC_INTERRUPT_PRIORITY_IS_VALID())` inside the `FromISR` API (or in `vPortValidateInterruptPriority()`) fires, and if asserts are disabled, masking of FreeRTOS critical sections is ineffective → the scheduler's lists can be corrupted by an "interrupt" FreeRTOS believes cannot preempt it.

**Fix:** Note that the value passed to `NVIC_SetPriority()` is the **unshifted** priority (the kernel shifts it into position). With 4 priority bits implemented on the Cortex-M4 (the typical configuration), valid priorities are 0..15, so the ADC interrupt must be set numerically in **5..15** — e.g. 5:

```c
configASSERT( 5 >= configMAX_SYSCALL_INTERRUPT_PRIORITY );
NVIC_SetPriority(ADC_IRQn, 5); /* numerically >= 5 = at or below syscall threshold */
```

---

## Bug 4 — Queue item size mismatch: queue created with `sizeof(uint32_t)`, but `uint16_t` objects are sent/received

**Code:**
```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, portMAX_DELAY);      /* sends 2-byte object */
...
uint16_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY);     /* expects 4-byte object */
adcQueue = xQueueCreate(16, sizeof(uint32_t));  /* queue slots are 4 bytes */
```

**Failure mode:** The queue copies 4 bytes per item, but the sender only supplies a 2-byte object on its stack — the queue reads 2 bytes past `val` (garbage). Worse, the receiver writes 4 bytes into a 2-byte stack variable `v` → **stack corruption** of the task's frame (return address/neighbouring locals smashed). Also `v` ends up with only the low 16 bits meaningful at best.

**Fix:** Make types consistent. Since ADC values here are 16-bit, create the queue with `sizeof(uint16_t)`:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```
(or use `uint32_t` everywhere if you want zero padding guarantees).

---

## Bug 5 — `sampleCount` shared between ISR and task without `volatile`

**Code:**
```c
static uint32_t sampleCount;   /* written in ISR, read in task */
sampleCount++;
```

**Failure mode:** Not declared `volatile`, so the compiler may cache it in a register in `ProcessTask` (the loop body doesn't visibly modify it), and the task can print a stale value forever. (The 32-bit aligned load/store itself is atomic on Cortex-M4, so the read is not torn — but without `volatile` the *compiler* can break the program.) Also, the value printed is taken after `xQueueReceive`, so it may already include the just-received sample — an off-by-one race in semantics.

**Fix:** `static volatile uint32_t sampleCount;` and, if exact per-sample accounting matters, take a single consistent snapshot at the point of use (or better: carry the count in the queue item / protect with the existing lock).

---

## Bug 6 — Return values of `xSemaphoreCreateBinary()` / `xQueueCreate()` not checked

**Code:**
```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
```

**Failure mode:** If the heap is exhausted, these return `NULL`. The code then calls `xQueueSend*`/`xSemaphoreTake` with `NULL` handles → dereference of NULL inside the queue/semaphore code → hard fault (and the ADC interrupt is already enabled by then).

**Fix:** Check both handles (and `configASSERT`) before enabling the interrupt and starting the scheduler.

---

## Bug 7 — Task stack far too small (`xTaskCreate(..., 64, ...)` plus `sprintf`)

**Code:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** The third argument is in **words** (on Cortex-M, 64 words = 256 bytes). The task calls `sprintf()` (newlib's formatter needs hundreds of bytes) plus `SPI_Write()` on top. Result: **stack overflow** — the task writes past its stack into other memory (often the next task's stack or the heap) → corruption, `configCHECK_FOR_STACK_OVERFLOW` trip, or hard fault. Also the return value is unchecked, so if creation fails the program still starts a scheduler with no task.

**Fix:** Give a realistically sized stack (e.g. 512 words), store the result, and check it:
```c
BaseType_t xCreated = xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
configASSERT(xCreated == pdPASS);
```
(Never put the `xTaskCreate()` call itself inside `configASSERT()` — see Bug 8 note below; the same applies to any side-effecting call.)

---

## Bug 8 — Unsafe `sprintf` and wrong/marginal format specifiers

**Code:**
```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:**
- `sprintf` has no bounds checking; any format change that lengthens the string overflows `buf[64]`.
- `v` is `uint16_t`, promoted to `int`; `%u` expects `unsigned int` — works in practice after promotion but should be explicit.
- `sampleCount` is `uint32_t`; on arm-none-eabi `uint32_t` is `unsigned int`, so `%lu` is the wrong conversion (UB; some printf implementations mis-parse it). Use `%u` or `PRIu32`.

**Fix:**
```c
#include <inttypes.h>
int n = snprintf(buf, sizeof(buf), "ADC=%u total=%" PRIu32 "\r\n",
                 (unsigned)v, total);
```
Pass `total` as `uint32_t` directly so the `PRIu32` specifier matches the argument type (no cast). Also: don't wrap side-effecting calls (like `xTaskCreate()`, shown in Bug 7) inside `configASSERT()` — many release builds define `configASSERT` as empty, which would then silently skip the call entirely. Assign the result to a variable first and assert on the variable.

---

## Bug 9 — Binary semaphore used as a mutex: no priority inheritance

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
SPI_Write(buf, strlen(buf));
xSemaphoreGive(spiLock);
```

**Failure mode:** A binary semaphore has no priority inheritance. If a high-priority task also needs `spiLock` and a low-priority task holds it, the high-priority task blocks indefinitely → classic **priority inversion / convoying** (potentially unbounded, since a lower-priority ISR-fed workload can keep the lock busy). (Separately, note the *initial state* problem: the semaphore starts empty, so the first take blocks forever — see Bug 1.)

**Fix:** Use a mutex: `spiLock = xSemaphoreCreateMutex();` (mutexes start unlocked, support priority inheritance, and must be given by the owning task, which this code does).

---

## Bug 10 — Missing/incorrect headers and unchecked `SPI_Write` result

**Code:**
```c
SPI_Write(buf, strlen(buf));
```
(no `#include <stdio.h>`, `<string.h>`, `<stdint.h>`, or FreeRTOS headers shown)

**Failure mode:** `strlen`/`sprintf` without `<string.h>`/`<stdio.h>` → implicit declarations (error in C99+, and `strlen`'s return would be mis-assumed as `int`). `SPI_Write`'s return is ignored, so SPI bus errors/failure are silently lost.

**Fix:** Include all needed headers and check the driver's return value.

---

## Line-by-line audit of the original snippet

| Line | Verdict |
|---|---|
| `static QueueHandle_t adcQueue;` | OK |
| `static SemaphoreHandle_t spiLock;` | OK (type choice → Bug 9 design issue) |
| `static uint32_t sampleCount;` | Bug 5 (missing `volatile`) |
| `uint16_t val = ADC1->DR;` | OK (but size feeds Bug 4) |
| `xQueueSend(adcQueue, &val, portMAX_DELAY);` | Bugs 2, 4 |
| `sampleCount++;` | Bug 5 |
| `uint16_t v;` | Bug 4 (4-byte receive into 2-byte object) |
| `char buf[64];` | OK size-wise; see Bug 8 |
| `xQueueReceive(..., &v, portMAX_DELAY)` | Bug 4 |
| `xSemaphoreTake/Give` | Bug 9 (and Bug 1: first take blocks forever) |
| `sprintf(... %lu ..., sampleCount)` | Bug 8 |
| `SPI_Write(buf, strlen(buf));` | Bug 10 |
| `spiLock = xSemaphoreCreateBinary();` | Bugs 1, 6, 9 (starts empty; unchecked; wrong type) |
| `adcQueue = xQueueCreate(16, sizeof(uint32_t));` | Bugs 4, 6 |
| `NVIC_SetPriority(ADC_IRQn, 0);` | Bug 3 |
| `NVIC_EnableIRQ(ADC_IRQn);` | OK only after priority fixed & handles checked |
| `xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);` | Bugs 6, 7 |
| `vTaskStartScheduler(); for(;;);` | OK |

---

## Corrected program

```c
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <string.h>
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;

/* ADC interrupt must run at a priority NUMERICALLY >= configMAX_SYSCALL_INTERRUPT_PRIORITY.
 * NVIC_SetPriority takes the UNSHIFTED priority; with 4 priority bits (M4) valid
 * values are 0..15, so 5 is the lowest legal choice here. */
#define ADC_IRQ_PRIORITY  5   /* >= 5 given configMAX_SYSCALL_INTERRUPT_PRIORITY = 5 */

void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;
    BaseType_t woken = pdFALSE;

    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
        /* Queue full: drop this sample rather than blocking in an ISR */
    } else {
        sampleCount++;
    }

    if (woken != pdFALSE) {
        portYIELD_FROM_ISR();
    }
}

void ProcessTask(void *arg) {
    (void)arg;
    uint16_t v;
    char buf[64];

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;

            xSemaphoreTake(spiLock, portMAX_DELAY);

            total = sampleCount;               /* consistent snapshot */
            int n = snprintf(buf, sizeof(buf), "ADC=%u total=%" PRIu32 "\r\n",
                             (unsigned)v, total);
            if (n > 0 && (size_t)n < sizeof(buf)) {
                /* Check the driver result per your SPI API contract */
                (void)SPI_Write(buf, (uint32_t)n);
            }

            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    /* Mutex with priority inheritance instead of a plain binary semaphore.
     * A mutex starts in the unlocked (available) state, so the first
     * xSemaphoreTake() in ProcessTask succeeds (unlike xSemaphoreCreateBinary(),
     * which starts empty — Bug 1). */
    spiLock = xSemaphoreCreateMutex();
    configASSERT(spiLock != NULL);

    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    configASSERT(adcQueue != NULL);

    configASSERT(ADC_IRQ_PRIORITY >= configMAX_SYSCALL_INTERRUPT_PRIORITY);
    NVIC_SetPriority(ADC_IRQn, ADC_IRQ_PRIORITY);
    NVIC_EnableIRQ(ADC_IRQn);

    /* Store the result first; never put xTaskCreate() inside configASSERT(),
     * which may be compiled out as empty in release builds. */
    BaseType_t xCreated = xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
    configASSERT(xCreated == pdPASS);

    vTaskStartScheduler();

    /* Should never get here */
    for (;;);
}
```