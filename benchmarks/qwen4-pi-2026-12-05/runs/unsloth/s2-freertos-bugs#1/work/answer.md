# FreeRTOS Bug Hunt — Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

## Bug 1: FreeRTOS API called from an interrupt that is *above* the max syscall priority

```c
NVIC_SetPriority(ADC_IRQn, 0);   // priority 0 = highest, i.e. above (lower numerically than) 5
```

**Failure mode:** On Cortex-M, *lower numeric value = higher priority*. An ISR at priority 0 preempts even critical sections and anything running at a masked priority. Any interrupt whose priority is *more aggressive* than `configMAX_SYSCALL_INTERRUPT_PRIORITY` (here 5) is **not allowed to call any FreeRTOS API**. `xQueueSend()` touches the queue's ready lists and may unblock a higher-priority task; that task could immediately preempt the critical section that was protecting kernel data structures while the ISR is mid-update → ready-list corruption, duplicated/lost list entries, hard faults, or scheduler crashes. (FreeRTOS would trigger its `configASSERT` if one were enabled.)

**Fix:** Set the ISR priority to a numerically equal-or-greater value than the max syscall priority:

```c
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); // 5 or higher
```

Also make sure the NVIC priority grouping leaves enough implementation bits (`NVIC_SetPriorityGrouping`), otherwise the value 5 may not even be expressible.

---

## Bug 2: Blocking (`portMAX_DELAY`) inside an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // called from ADC_IRQHandler
```

**Failure mode:** ISRs can never block. If the queue is full, `portMAX_DELAY` makes the ISR "wait" forever (or the kernel asserts / the task blocks an ISR context — undefined behavior). Worse, if the queue is empty and a task wakes, the wake can happen while the scheduler isn't running (e.g., ADC fires during `main` before `vTaskStartScheduler()`), corrupting state.

**Fix:** Use a non-blocking send from the ISR with a dropped-sample counter, and use the `FromISR` API variants:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;
    if (xQueueSendToBackFromISR(adcQueue, &val, &woken) != pdTRUE) {
        droppedCount++;              // or overwrite oldest sample
    }
    portYIELD_FROM_ISR(woken);       // request context switch if a task unblocked
}
```

(Equivalently, keep `xQueueSendToBack` which maps to the FromISR version in ISRs, but the timeout must be `0`, never `portMAX_DELAY`.)

---

## Bug 3: Queue item size mismatch (queue of `uint32_t`, sending `uint16_t`)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // 4-byte items
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                // sends a 2-byte object
```

**Failure mode:** The queue copies `uxItemSize` (4) bytes from the sender's variable. Only 2 bytes of `val` are defined; the other 2 bytes are read out of the ISR's stack frame (garbage). On little-endian the receiver's low half happens to be correct, but this is undefined behavior and reads uninitialized memory. It also wastes queue RAM.

**Fix:** Make the sizes match:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

---

## Bug 4: `sampleCount` shared between ISR and task with no protection and no `volatile`

```c
static uint32_t sampleCount;      // not volatile
...
sampleCount++;                    // in ISR
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);  // in task
```

**Failure mode:**
- **Race / lost updates:** `sampleCount++` is a read-modify-write. Since the ISR now (correctly) runs at a priority the task critical sections mask, and the task reads it non-atomically, the task can read a torn/stale value; if any other writer existed, increments could be lost.
- **No `volatile`:** the compiler is free to cache `sampleCount` in a register or hoist the read out of loops, so the task may never observe ISR updates.

**Fix:**

```c
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) { ...; sampleCount++; ... }   // single RMW, only ISR writes

// in the task, take a snapshot atomically:
uint32_t n;
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
snprintf(buf, sizeof(buf), "ADC=%u total=%" PRIu32 "\r\n", v, n);
```

(If only the ISR ever increments it, the critical section around the *read* is enough on a 32-bit core; `volatile` is still required.)

---

## Bug 5: Task stack is far too small (64 words for a task using `sprintf`)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** `ProcessTask` declares `char buf[64]` plus `v`, plus the stack frames of `sprintf`/`strlen`/`SPI_Write`. `sprintf` alone commonly needs 50–150+ bytes of stack. 64 words = 256 bytes total → immediate stack overflow, corrupting whatever is below the task's stack (often the next task's TCB or stack) with silent, hard-to-debug failures.

**Fix:** Give it a realistic stack and check the return value:

```c
if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) != pdPASS) { /* handle error */ }
```

(Also enable `configCHECK_FOR_STACK_OVERFLOW` / use stack high-water marks to verify.)

---

## Bug 6: Binary semaphore used as a mutual-exclusion lock → priority inversion

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
... SPI_Write ...
xSemaphoreGive(spiLock);
```

**Failure mode:** A binary counting semaphore has **no priority inheritance**. Classic priority inversion: a high-priority task waits for the SPI bus; a low-priority task holds it while a medium-priority task preempts the holder — the high-priority task is now blocked indefinitely by medium-priority work. Binary semaphores are for signaling, not mutual exclusion.

**Fix:** Use a mutex (which implements priority inheritance):

```c
spiLock = xSemaphoreCreateMutex();
```

(If the lock could ever be given from an ISR or from a different task than the taker, use `xSemaphoreGetMutexHolder()`/counting-semaphore discipline instead — but here a mutex is correct.)

---

## Bug 7: Interrupt enabled before the system is ready (ordering)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));
NVIC_SetPriority(ADC_IRQn, 0);
NVIC_EnableIRQ(ADC_IRQn);       // <-- ISR can fire now, during main(), before scheduler starts
xTaskCreate(...);
vTaskStartScheduler();
```

**Failure mode:** Once `NVIC_EnableIRQ` runs, the ADC ISR can fire while `main()` is still executing — before the scheduler has started and before `ProcessTask` exists. Any ISR API use at that point (especially a blocking one, see Bug 2) hangs or corrupts the kernel before it has ever run. Even with the fixes above it's fragile.

**Fix:** Enable the interrupt last, after all objects are created, or better, keep it disabled until the producer/consumer are up:

```c
spiLock  = xSemaphoreCreateMutex();
adcQueue = xQueueCreate(16, sizeof(uint16_t));
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);
if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS) {
    NVIC_EnableIRQ(ADC_IRQn);   // enable only after the consumer task exists
    vTaskStartScheduler();
}
```

---

## Bug 8: Unbounded `sprintf` into a fixed buffer (latent overflow)

```c
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** `sprintf` has no bounds. With the current format the worst case (~28 chars) fits, but any format change (extra fields, longer labels) silently overflows `buf` and smashes the stack. Also `%lu` is not guaranteed to match `uint32_t` on all ARM toolchains (`uint32_t` is `unsigned int` on some ABIs), producing wrong output.

**Fix:**

```c
#include <inttypes.h>
snprintf(buf, sizeof(buf), "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, n);
```

---

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | ISR priority 0 above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) calling API | Critical |
| 2 | `portMAX_DELAY` (blocking) inside ISR | Critical |
| 3 | Queue item size (`uint32_t`) ≠ sent object (`uint16_t`) | High |
| 4 | Shared `sampleCount` without `volatile` / critical section | High |
| 5 | 64-word task stack vs. `sprintf` + locals → overflow | Critical |
| 6 | Binary semaphore as mutex → no priority inheritance | Medium |
| 7 | IRQ enabled before scheduler/task exist | Medium |
| 8 | Unbounded `sprintf` / wrong printf format | Low/Latent |

### Corrected sketch

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;
    if (xQueueSendToBackFromISR(adcQueue, &val, &woken) == pdTRUE) {
        sampleCount++;
    }
    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg) {
    uint16_t v; char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t n;
            taskENTER_CRITICAL();
            n = sampleCount;
            taskEXIT_CRITICAL();
            xSemaphoreTake(spiLock, portMAX_DELAY);
            snprintf(buf, sizeof(buf), "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, n);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    NVIC_SetPriorityGrouping(2); // enough impl bits for priority 5
    NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY);
    if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS) {
        NVIC_EnableIRQ(ADC_IRQn);
        vTaskStartScheduler();
    }
    for (;;);
}
```