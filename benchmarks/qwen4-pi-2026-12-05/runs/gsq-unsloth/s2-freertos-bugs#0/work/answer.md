# FreeRTOS Bug Review

## Bug 1: FreeRTOS API called from an ISR without the `FromISR` variants

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // in ADC_IRQHandler
```

**Failure mode:** `xQueueSend()` assumes task context: it can block and performs a context switch check that is invalid inside an interrupt. Calling it from an ISR corrupts kernel state / triggers an assertion, and `portMAX_DELAY` is explicitly forbidden in interrupt handlers (an ISR must never block).

**Fix:** use the `FromISR` API and handle the yield:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
        // queue full: drop sample or overwrite oldest
    }
    sampleCount++;               // see Bug 3
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Bug 2: ADC interrupt priority is above the FreeRTOS syscall threshold

```c
NVIC_SetPriority(ADC_IRQn, 0);   // with configMAX_SYSCALL_INTERRUPT_PRIORITY = 5
```

**Failure mode:** On Cortex-M, lower numeric value = higher urgency. Priority 0 is *more urgent* than `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, so this ISR can preempt the kernel even while it is inside a critical section. FreeRTOS forbids calling its APIs from interrupts more urgent than the threshold — the queue/semaphore operations in this ISR will corrupt kernel data structures (exactly the API call in Bug 1 makes this fatal).

**Fix:** set the priority numerically ≥ 5:

```c
NVIC_SetPriority(ADC_IRQn, 5);   // == configMAX_SYSCALL_INTERRUPT_PRIORITY or lower urgency
```

(Optionally also set `NVIC_SubPriority` so it has a defined preemption level.)

## Bug 3: `sampleCount` race — non-atomic increment and non-`volatile`

```c
static uint32_t sampleCount;
...
sampleCount++;              // in ISR
... sprintf(buf, "... total=%lu", sampleCount);   // in task
```

**Failure mode:**
- Not declared `volatile`, so the compiler may cache/reorder the read in `ProcessTask` and the task may never observe updates (or observe a stale value).
- `sampleCount++` is read-modify-write. If any *task* context also modified it, a task could be preempted mid-increment by the ISR and the count would be lost. (With only the ISR writing it, the remaining issue is visibility/ordering.)
- It is incremented *after* `xQueueSendFromISR`, so `ProcessTask` can wake and print a `total` that is one behind the sample it just received — an off-by-one in the reported count.

**Fix:** make it `volatile` and update it consistently; if multiple contexts touch it, guard with `taskENTER_CRITICAL()` or make it atomic. Increment before waking the consumer, or pass the count with the queue message:

```c
static volatile uint32_t sampleCount;
...
taskENTER_CRITICAL();
sampleCount++;
taskEXIT_CRITICAL();   // in task-context writers; ISR writes can be plain
```

Or, cleaner: send the counter value in the queue payload so the consumer doesn't share state at all.

## Bug 4: Queue element size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // 4-byte items
xQueueSend(adcQueue, &val, ...);                 // val is uint16_t (2 bytes)
xQueueReceive(adcQueue, &v, ...);                // v is uint16_t
```

**Failure mode:** The queue stores 4-byte items but the ISR sends the address of a 2-byte object. `xQueueSendFromISR` will copy 4 bytes from `&val`, reading 2 bytes past the variable, and the task's `uint16_t v` receives only half of the stored item. Result: garbage values, stack memory leakage into the queue, and undefined behavior.

**Fix:** make sender, queue and receiver agree — since ADC data is 16-bit:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
// ISR sends sizeof(uint16_t) item; task receives into uint16_t v
```

(Alternatively use `uint32_t val` everywhere, but `uint16_t` matches the hardware.)

## Bug 5: Insufficient task stack for `ProcessTask`

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** `usStackDepth` is in words, so 64 words = 256 bytes must hold: the local `char buf[64]`, `sprintf` internals (printf-family routines commonly use 100+ bytes), the queue-receive path, and the FreeRTOS context save. This will overflow the stack, corrupting adjacent memory or tripping the stack-overflow hook.

**Fix:** give the task a realistic stack (check with `uxTaskGetStackHighWaterMark` / `configCHECK_FOR_STACK_OVERFLOW`), e.g.:

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, &procHandle);
```

Also prefer `snprintf(buf, sizeof(buf), ...)` over `sprintf` to bound the write.

## Bug 6: Binary semaphore used as a mutex without priority inheritance

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** As a "lock" held across `SPI_Write`, a binary semaphore has no priority-inheritance: a high-priority task can block on `spiLock` while a low-priority task holds it and lower-priority tasks run, causing unbounded priority inversion. A binary semaphore also cannot reliably recover if the holder is deleted while holding it.

**Fix:** use a mutex for mutual exclusion:

```c
spiLock = xSemaphoreCreateMutex();
```

and check the return value of `xSemaphoreGive(spiLock)` (should be `pdPASS`).

## Bug 7: `main` ignores the return handles of kernel object creation

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** No check that queue creation or task creation succeeded. On memory exhaustion, `xQueueCreate` returns `NULL` and the ISR calls `xQueueSendFromISR(NULL, ...)` — a crash inside the interrupt; a failed `xTaskCreate` means the scheduler starts with no work and the loop hangs.

**Fix:** check for `NULL` (and `pdPASS`) before starting the scheduler:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
configASSERT(adcQueue != NULL);
...
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, &procHandle);
configASSERT(procHandle != NULL);
```

## Summary of corrected code

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;
    taskENTER_CRITICAL();
    sampleCount++;
    taskEXIT_CRITICAL();
    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
        /* queue full: drop or overwrite oldest sample */
    }
    portYIELD_FROM_ISR(woken);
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
    configASSERT(spiLock && adcQueue);

    NVIC_SetPriority(ADC_IRQn, 5);          /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
    NVIC_EnableIRQ(ADC_IRQn);

    BaseType_t ok = xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    configASSERT(ok == pdPASS);

    vTaskStartScheduler();
    for (;;);
}
```