# Bug Hunt: FreeRTOS ADC/SPI Sample Code

Assumptions: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` (on Cortex-M all 8 priority bits are implemented, so priority 0 is the *most* urgent and 7 the *least*). "Higher urgency" = lower numeric NVIC priority number.

---

## Bug 1 — ISR calls a blocking API at a priority more urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);          // priority 0 = above the 5 cutoff
xQueueSend(adcQueue, &val, portMAX_DELAY);  // blocking + non-FromISR API in an ISR
```

**Failure mode:** FreeRTOS forbids calling any `xxx` API (including `xQueueSend`, and anything with a timeout) from an interrupt whose NVIC priority is numerically **below** `configMAX_SYSCALL_INTERRUPT_PRIORITY` (i.e. more urgent than 5). Such an ISR can preempt the scheduler/critical sections; with a timeout it can even block forever, and `configASSERT` will fire (or silently corrupt kernel state if asserts are off).

**Fix:** Set the interrupt priority to at least 5 (numerically ≥ 5, e.g. 5), and use the `FromISR` API with yield handling:

```c
NVIC_SetPriority(ADC_IRQn, 5);   // or higher number = less urgent, >= 5

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t higherPrioWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &higherPrioWoken);
    sampleCount++;
    portYIELD_FROM_ISR(higherPrioWoken);
}
```

---

## Bug 2 — Wrong interrupt priority (consequence of Bug 1, but an independent defect)

Even setting the `FromISR` version aside, priority 0 leaves the ADC ISR able to preempt kernel critical sections. The fix above (`NVIC_SetPriority(ADC_IRQn, 5)` or any value ≥ 5) addresses this. This is the "priority rule" half of Bug 1; both parts must be fixed together.

---

## Bug 3 — Queue item-size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue stores 4-byte items
uint16_t val = ADC1->DR;                          // sends a 2-byte item
uint16_t v;  xQueueReceive(adcQueue, &v, ...);    // receives into 2 bytes
```

**Failure mode:** The queue is created for `uint32_t` (4-byte) items but the producer copies a `uint16_t` and the consumer reads into a `uint16_t`. The ISR writes 4 bytes from a 2-byte stack variable (reads past `val`), and the consumer only consumes 2 of the 4 bytes, so the remaining 2 bytes stay in the queue and desynchronize every subsequent item — data corruption and eventually `configASSERT` failures.

**Fix:** Make the types consistent, e.g.:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

or keep `uint32_t` everywhere:

```c
uint32_t val = ADC1->DR;   // ISR
uint32_t v;                // task
```

---

## Bug 4 — Binary semaphore used as a mutual-exclusion lock (priority inversion)

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** A binary semaphore has **no priority inheritance**. If a low-priority task holds `spiLock` and is preempted by a medium-priority task that spins on other resources (or the medium task just hogs the CPU), the low task can't release the lock for an unbounded time — classic unbounded priority inversion; high-priority tasks block behind it. The correct primitive for a mutex is `xSemaphoreCreateMutex()` (with priority inheritance enabled, `configUSE_MUTEXES`).

**Fix:**

```c
spiLock = xSemaphoreCreateMutex();
```

(`xSemaphoreTake`/`xSemaphoreGive` usage in the task stays the same.)

---

## Bug 5 — Task stack far too small (64 words)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** The stack size argument is in **words** (64 words = 256 bytes here). `ProcessTask` has a `char buf[64]`, calls `sprintf` (which itself uses a lot of stack), `SPI_Write`, and queue/semaphore calls. 256 bytes will overflow, corrupting adjacent memory / the next task's stack — random crashes.

**Fix:** Give it a realistic stack, e.g.:

```c
xTaskCreate(ProcessTask, "proc", 256 /* words */, NULL, 2, NULL);
```

(size chosen with headroom; verify with `uxTaskGetStackHighWaterMark` / stack overflow hook).

---

## Bug 6 — Missing interrupt-flag handling in the ISR

**Failure mode:** `ADC_IRQHandler` reads `ADC1->DR` but never clears the ADC interrupt/source flag (nor handles spurious sources). The interrupt re-fires immediately → ISR livelock; the scheduler and all lower-priority work starve. Also, reading `DR` may clear the flag only on some hardware — never rely on that.

**Fix:** Explicitly clear the event and check the source before serving, e.g.:

```c
void ADC_IRQHandler(void) {
    if (ADC1->SR & ADC_SR_EOC) {              // example flags
        uint16_t val = ADC1->DR;
        ADC1->SR = ~ADC_SR_EOC;               // clear (per actual hardware)
        ...
    }
    // handle/disable any other enabled ADC interrupt sources
}
```

---

## Bug 7 — `sampleCount++` is a read-modify-write shared across ISR/task (minor, worth fixing)

**Failure mode:** `sampleCount` is incremented in the ISR and read (formatted into `buf`) by the task. On Cortex-M4 a single 32-bit word access is atomic, so no *torn* value, and since only the ISR writes it there is no lost update here — but it is a data race by C semantics, and the pattern breaks the moment any task also modifies `sampleCount`. If a task ever increments it, an update will be lost unless protected.

**Fix (robust pattern):** guard task-side access with a critical section, or protect all writers:

```c
taskENTER_CRITICAL();
uint32_t total = sampleCount;   // snapshot
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
```

Also cast to `unsigned long` for the `%lu` conversion (portability; on 32-bit ARM `unsigned int` ≠ `unsigned long` in the type system even though both are 32 bits).

---

## Non-bugs / OK

- `xSemaphoreGive(spiLock)` from the task (not the ISR) with the plain API is fine.
- Blocking `xQueueReceive`/`xSemaphoreTake` in the task is fine.
- The `for(;;);` after `vTaskStartScheduler()` is fine (only reached if the scheduler fails to start).
- Not checking the return values of `xQueueCreate`/`xSemaphoreCreate*`/`xTaskCreate` is a robustness gap, not a functional bug — recommend checking for `NULL` and handling failure.

---

## Corrected code

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static uint32_t sampleCount;

void ADC_IRQHandler(void) {
    if (ADC1->SR & ADC_SR_EOC) {                 // clear per real hardware
        uint16_t val = ADC1->DR;
        ADC1->SR = ~ADC_SR_EOC;
        BaseType_t woken = pdFALSE;
        xQueueSendFromISR(adcQueue, &val, &woken);
        sampleCount++;
        portYIELD_FROM_ISR(woken);
    }
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;
            taskEXIT_CRITICAL();

            xSemaphoreTake(spiLock, portMAX_DELAY);
            int n = sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
            SPI_Write(buf, n);
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    configASSERT(spiLock && adcQueue);

    NVIC_SetPriority(ADC_IRQn, 5);   // must be >= configMAX_SYSCALL_INTERRUPT_PRIORITY
    NVIC_EnableIRQ(ADC_IRQn);

    configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
    vTaskStartScheduler();
    for (;;);
}
```

## Summary table

| # | Bug | Severity | Fix |
|---|-----|-----------|-----|
| 1 | Blocking `xQueueSend` + priority 0 in ISR (violates max-syscall-priority rule) | Critical | `xQueueSendFromISR` + `portYIELD_FROM_ISR`, priority ≥ 5 |
| 2 | NVIC priority 0 more urgent than cutoff | Critical | `NVIC_SetPriority(ADC_IRQn, 5)` |
| 3 | Queue sized `uint32_t`, items are `uint16_t` | Critical | Consistent types (`sizeof(uint16_t)`) |
| 4 | Binary semaphore as mutex → priority inversion | High | `xSemaphoreCreateMutex()` |
| 5 | 64-word stack with `buf[64]` + `sprintf` | High | Bigger stack, e.g. 256 words |
| 6 | ISR never clears interrupt flag → livelock | High | Clear the ADC flag in the handler |
| 7 | Unsynchronized `sampleCount` access + `%lu` type mismatch | Low | Snapshot under critical section, cast to `unsigned long` |