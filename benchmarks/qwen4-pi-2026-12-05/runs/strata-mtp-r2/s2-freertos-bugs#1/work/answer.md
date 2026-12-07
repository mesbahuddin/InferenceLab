# FreeRTOS Bug Report (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — ISR runs at a priority too high to call FreeRTOS APIs

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** On Cortex-M, lower numeric = higher urgency, so priority `0` is *more* urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5). Any ISR more urgent than that must never call `xQueueSend`/`xSemaphoreTake`/etc. The ADC interrupt can preempt the kernel mid-operation (e.g. while it manipulates a queue or the ready list), corrupting kernel data structures — deadlocks, corrupted lists, or hard faults.

**Fix:** Set the ISR priority numerically ≥ 5 (lower urgency or equal):

```c
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); // 5 or higher
```

## Bug 2 — Blocking API called from an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** `xQueueSend` with a nonzero block time may sleep the caller and perform a context switch — illegal inside an ISR. `portMAX_DELAY` from an ISR would block the interrupt forever (hang) or corrupt the scheduler.

**Fix:** Use the `FromISR` variant and request a yield if a higher-priority task was woken:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Bug 3 — Queue item size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // 4-byte items
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                 // writes only 2 bytes
```

**Failure mode:** Items are 4 bytes but only 2 are written per send. `ProcessTask` reads 4 bytes; the upper half is whatever garbage was on the producer stack / previous item, so received values are corrupted (`v` has junk in its high 16 bits).

**Fix:** Create the queue with the correct item size (or widen the variable):

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

## Bug 4 — `sampleCount` accessed from ISR and task without protection (and not `volatile`)

```c
sampleCount++;                       // ISR: non-atomic read-modify-write
sprintf(buf, "... total=%lu ...", sampleCount);  // task: unsynchronized read
```

**Failure mode:**
- `sampleCount++` is a load/modify/store. If the ISR fires between the task's load and store (or vice-versa), increments are lost — the counter is wrong.
- Without `volatile`, the compiler may cache `sampleCount` in a register in `ProcessTask`, so it never sees ISR updates.
- The value read by the task can also be torn/stale relative to the queue contents.

**Fix:** Declare it `volatile` and guard the ISR update with a critical section (allowed once Bug 1 is fixed), or avoid touching shared state in the ISR entirely:

```c
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    ...
    taskENTER_CRITICAL();       // only legal at IRQ priority >= 5 (see Bug 1)
    sampleCount++;
    taskEXIT_CRITICAL();
    ...
}
```

Alternatively, let the task derive the count (it receives every sample), removing the shared variable altogether.

## Bug 5 — Binary semaphore starts "empty": first `xSemaphoreTake` deadlocks

```c
spiLock = xSemaphoreCreateBinary();   // initial state: unavailable (0)
...
xSemaphoreTake(spiLock, portMAX_DELAY);  // in ProcessTask, first iteration
```

**Failure mode:** `xSemaphoreCreateBinary()` creates the semaphore in the *not-available* state. `ProcessTask` takes it before anyone gives it, so with `portMAX_DELAY` it blocks forever — no SPI output is ever produced. (Unlike a counting semaphore/mutex, a binary semaphore created this way needs an initial `xSemaphoreGive`.)

**Fix:** Either give it once at creation, or better use Bug 6's fix:

```c
spiLock = xSemaphoreCreateBinary();
xSemaphoreGive(spiLock);   // make it initially available
```

## Bug 6 — Binary semaphore used as a mutex → priority inversion

**Failure mode:** `spiLock` protects a shared resource (the SPI bus), but a binary semaphore has **no priority inheritance**. If a low-priority task holds the lock and a high-priority task blocks on it, any medium-priority task can preempt the holder, pinning the high-priority task for an unbounded time (classic Mars Pathfinder priority inversion). `xSemaphoreGive` from a different task than the taker is also fragile with binary semaphores.

**Fix:** Use a mutex:

```c
spiLock = xSemaphoreCreateMutex();
// mutexes start available; take/give in the same task (ProcessTask) as now
```

(Note: `SPI_Write` must then never be called with interrupts/scheduler in a state that makes mutex use illegal, which holds in a normal task context.)

## Bug 7 — Task stack far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** The stack size is in *words*, so 64 = 256 bytes. `ProcessTask` alone has a 64-byte local `buf`, and `sprintf`/`strlen`/`SPI_Write` add several dozen bytes of frame plus `sprintf`'s own (large) stack usage. The task will overflow its stack, corrupting adjacent memory — often another task's stack or the heap — causing random crashes.

**Fix:** Give the task a realistically sized stack (words):

```c
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL); // 2 KiB; validate with uxTaskGetStackHighWaterMark()
```

Optionally also `configCHECK_FOR_STACK_OVERFLOW` = 2 during development.

## Minor / stylistic notes (not bugs per se)

- `%lu` for `uint32_t` is fine on ARM (32-bit `unsigned long`), but `%lu` with a `(unsigned long)` cast or `PRIu32` is more portable.
- The `sprintf` output ("ADC=65535 total=4294967295\r\n" ≈ 27 chars) fits in `buf[64]`, so no overflow there.
- `NVIC_SetPriority` is correctly called before `NVIC_EnableIRQ` (order-wise), only the value is wrong (Bug 1).

## Corrected sketch

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    taskENTER_CRITICAL();
    sampleCount++;
    taskEXIT_CRITICAL();

    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            int n = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                             (unsigned)v, (unsigned long)sampleCount);
            SPI_Write(buf, n);
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); // 5
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;);
}
```