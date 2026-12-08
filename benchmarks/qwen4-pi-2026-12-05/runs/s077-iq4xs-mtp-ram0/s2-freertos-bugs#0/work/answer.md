# FreeRTOS Bug Report (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — Blocking API call (`xQueueSend` with `portMAX_DELAY`) inside an ISR

**Code:**
```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);
}
```

**Failure mode:** FreeRTOS's non-`FromISR` API functions must never be called from an interrupt. `xQueueSend(..., portMAX_DELAY)` will try to block the *interrupt* by invoking the scheduler — this corrupts kernel state / crashes, or at best hangs the CPU (the "blocked" context is the ISR, which never returns). Also, if the queue is full the ISR would block forever, deadlocking the whole system.

**Fix:** Use the `FromISR` variant with a zero timeout and handle the "queue full" case:
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
    // queue full: drop sample, count overflow, etc.
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

## Bug 2 — Interrupt priority violates `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** With `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, only interrupts with priority **numerically >= 5** (logically lower/equal urgency) may call FreeRTOS API functions. Priority 0 is *above* the cutoff, so:
- The assertion `configASSERT` in the kernel fires (if enabled).
- Without assertions, the ISR can preempt kernel critical sections (which run masked at priority 5..15), corrupting ready lists / critical data structures and causing random scheduler failures.

**Fix:** Set the priority numerically at or below 5 (e.g. 5, or higher number = lower priority):
```c
NVIC_SetPriority(ADC_IRQn, 5); // must be >= configMAX_SYSCALL_INTERRUPT_PRIORITY
```
(Also set `NVIC_SetPriorityGrouping` so 5 maps correctly in the implemented priority bits.)

## Bug 3 — Queue item size mismatch (`uint32_t` queue, `uint16_t` item)

**Code:**
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t)); // 4-byte items
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);              // 2-byte object copied
...
xQueueReceive(adcQueue, &v, ...);             // v is uint16_t
```

**Failure mode:** The queue copies 4 bytes from a 2-byte stack variable — reading 2 bytes past `val` (garbage), and the receiver reads 4 bytes into a 2-byte variable, corrupting adjacent stack (`buf`, saved registers). Undefined behavior / stack corruption.

**Fix:** Use one consistent type everywhere:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t)); // match the item type
// or make val uint32_t if a 4-byte queue is intended
```

## Bug 4 — `sampleCount` shared between ISR and task without protection

**Code:**
```c
static uint32_t sampleCount;      // not volatile, no protection
void ADC_IRQHandler(void) { ...; sampleCount++; }
void ProcessTask(void *arg) { ... sprintf(buf, "... total=%lu", sampleCount); }
```

**Failure mode:** Two problems:
1. **Data race:** the ISR can fire in the middle of the task's read-modify-write or read, yielding a torn/stale count (on Cortex-M a 32-bit load is atomic, but the `++` in the ISR vs. concurrent read is still a race on the value, and with `-O2` the compiler may cache the non-`volatile` variable).
2. **Non-atomic `++` in the ISR is fine only if the task never writes it** — here the task only reads, so making it `volatile` plus a critical-section-protected read is sufficient.

**Fix:**
```c
static volatile uint32_t sampleCount;

// in the task:
uint32_t n;
taskENTER_CRITICAL();      // or portENTER_CRITICAL from ISR context rules
n = sampleCount;
taskEXIT_CRITICAL();
```
(If the task also modified it, the increment in the ISR would need `FromISR`-style protection too, or make `sampleCount` an atomic/protected counter.)

## Bug 5 — Binary semaphore used as a mutex → priority inversion

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
xSemaphoreGive(spiLock);
```

**Failure mode:** A binary semaphore/counter has **no priority inheritance** and does not track the owner. A high-priority task can block forever behind a low-priority task that holds the lock while a mid-priority task preempts it (classic Mars Pathfinder priority inversion). Worse, any task can `Give` a semaphore it never `Take`d, corrupting mutual exclusion.

**Fix:** Use a mutex (priority-inheritance capable):
```c
spiLock = xSemaphoreCreateMutex();
```
Take/give from the same task context (which is the case here).

## Bug 6 — Task stack too small (overflow)

**Code:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** 64 words = 256 bytes on Cortex-M. `ProcessTask` alone has a `char buf[64]`, plus `sprintf` (which pulls in heavy printf machinery, often needing hundreds of bytes of stack), plus exception stacking. This will overflow the task stack and corrupt adjacent memory.

**Fix:** Give a realistically sized stack and/or use a lighter formatting routine:
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL); // verify with uxTaskGetStackHighWaterMark
```

## Bug 7 — No return-value checks when creating kernel objects

**Code:**
```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
xTaskCreate(...);
```

**Failure mode:** If the heap is exhausted, these return `NULL` and the code proceeds to use `NULL` handles → hard fault. `vTaskStartScheduler` also returns on failure but the `for(;;);` hides it silently.

**Fix:** Check every handle (`if (adcQueue == NULL) { ...error path... }`) and the `xTaskCreate` status before starting the scheduler.

## Bug 8 — ISR does not clear the ADC interrupt source

**Code:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ...
}
```

**Failure mode:** Only `ADC1->DR` is read. If the end-of-conversion event is latched in a status register (e.g. `ADC1->SR` / IFC on STM32-style parts) and reading DR alone does not clear it, the IRQ will re-fire immediately forever, livelocking the CPU inside the ISR (starving all tasks). Even on parts where DR-read clears it, this is fragile and device-dependent.

**Fix:** Read the status register / clear the EOC flag as required by the ADC peripheral:
```c
void ADC_IRQHandler(void) {
    (void)ADC1->SR;          // or write the appropriate clear sequence
    uint16_t val = ADC1->DR;
    ...
}
```

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `portMAX_DELAY` blocking send in ISR; must use `...FromISR` + 0 timeout | Critical |
| 2 | IRQ priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) → API call illegal, kernel corruption | Critical |
| 3 | Queue item size `uint32_t` vs. `uint16_t` payload → stack corruption | Critical |
| 4 | `sampleCount` race, missing `volatile`/critical section | High |
| 5 | Binary semaphore used as mutex → priority inversion, no owner tracking | High |
| 6 | 64-word task stack with `buf[64]` + `sprintf` → stack overflow | Critical |
| 7 | No NULL/status checks on `xQueueCreate`, `xSemaphoreCreate*`, `xTaskCreate` | Medium |
| 8 | Interrupt source flag not cleared → possible IRQ storm | Medium |