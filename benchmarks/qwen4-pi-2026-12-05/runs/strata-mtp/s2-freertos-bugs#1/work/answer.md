# FreeRTOS Bug Hunt — Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

## Bug 1 — FreeRTOS API called from ISR with the non-`FromISR` variant

**Code:**
```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // in ADC_IRQHandler
```

**Failure mode:** `xQueueSend` is a task-level API. It assumes it can block and it does not perform the interrupt-safe bookkeeping FreeRTOS needs when called from an ISR context. Calling it from an ISR corrupts the ready lists / scheduler state, can hang the ISR waiting for a block that can never be resolved (a tick interrupt cannot preempt a higher-priority ISR), and typically crashes or deadlocks the kernel.

**Fix:** Use the `FromISR` variant with zero wait time, and yield if a higher-priority task was unblocked:
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

## Bug 2 — ISR NVIC priority (0) is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** On Cortex-M, a *numerically smaller* priority value means a *more urgent* interrupt. FreeRTOS may only call `...FromISR` APIs from interrupts whose priority is numerically **greater than or equal to** `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5). An interrupt at priority 0 preempts the kernel's critical sections, so any kernel call it makes can corrupt scheduler state — this violates the very rule the API docs state, and asserts trip in configASSERT-enabled builds.

**Fix:**
```c
NVIC_SetPriority(ADC_IRQn, 5);   // numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY
```

## Bug 3 — Queue item size mismatch (32-bit queue, 16-bit item sent)

**Code:**
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // queue of 4-byte items
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                // sends a 2-byte object
```

**Failure mode:** `xQueueSend` copies `uxItemSize` (4) bytes from `&val`. Since `val` is a 2-byte stack local, the copy reads 2 bytes of adjacent stack garbage into the queue, and the receiver's `uint16_t v` is filled from a 4-byte slot. The ADC samples are silently corrupted with stack noise.

**Fix:** Match the types:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

## Bug 4 — Binary semaphore used as a mutex (no priority inheritance, no ceiling)

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
...
xSemaphoreGive(spiLock);
```

**Failure mode:** A binary semaphore is a synchronization object, not a mutex:

- **No priority inheritance.** A low-priority task holding the lock can be preempted by a medium-priority task, producing unbounded priority inversion (the classic Mars Pathfinder failure). If the holder is a `ProcessTask`-style low-priority task and SPI users include high-priority tasks, the high-priority task stalls behind unrelated medium work.
- **No "ceiling" / holder tracking.** A binary semaphore can be "given" by a task that never took it (any task or ISR can give it), which can release the lock to the wrong task or corrupt the lock state entirely.
- Also, `xSemaphoreGive` from an ISR would be illegal, and taking with `portMAX_DELAY` while the holder is starved by inversion can look like a deadlock.

**Fix:** Use a mutex, which implements priority inheritance:
```c
spiLock = xSemaphoreCreateMutex();
```
(Mutexes must only be taken/given by the owning task context — which is the case here.)

## Bug 5 — Unsynchronized access to shared `sampleCount` (ISR + task race)

**Code:**
```c
static uint32_t sampleCount;
sampleCount++;                     // ADC_IRQHandler
sprintf(buf, "... total=%lu ...", sampleCount);  // ProcessTask
```

**Failure mode:** `sampleCount++` is a non-atomic read-modify-write. If the ISR fires in the middle of the task's 32-bit load (e.g., `LDR`/`STR` pair or a `sprintf` internal sequence that touches it), the increment is lost, or the task reads a torn/stale value. Additionally, the variable is not `volatile`, so the compiler may cache it and print a stale count even absent the race.

**Fix:** Protect with a critical section and declare it `volatile` (or make the ISR the sole writer and copy atomically):
```c
static volatile uint32_t sampleCount;
// ISR:
sampleCount++;
// Task:
uint32_t n;
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)n);
```
Note `taskENTER_CRITICAL()` masks interrupts up to `configMAX_SYSCALL_INTERRUPT_PRIORITY` — legal here since the task never calls a FromISR API inside it.

## Bug 6 — `ProcessTask` stack too small (64 words with a 64-byte buffer + `sprintf`)

**Code:**
```c
uint16_t v; char buf[64];
...
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** The stack must hold locals (`buf` = 64 bytes, plus `v`, saved registers), the `sprintf` call frame (which can be large; newlib's `vfprintf` can use hundreds of bytes), and FreeRTOS's own context frame. 64 words = 256 bytes on 32-bit — this overflows, corrupting adjacent memory (often the TCB or the next task's stack) in a way that only fails intermittently.

**Fix:** Size the stack generously and verify with `uxTaskGetStackHighWaterMark()`:
```c
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);  // 512 * sizeof(StackType_t) words
```
Prefer `snprintf(buf, sizeof(buf), ...)` as a defensive measure.

## Bug 7 — ISR never clears the ADC interrupt source

**Code:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ...
}
```

**Failure mode:** The handler reads `DR` but never clears the ADC's end-of-conversion / interrupt flag. On most ADC peripherals the pending flag stays asserted once set, so the CPU immediately re-enters the ISR forever: an interrupt storm that starves every task (and, since it's the highest-priority interrupt at 0, the tick and everything else). Even if some parts auto-clear on read, the handler doesn't check `SR`/status bits, so it can fire spuriously and enqueue junk.

**Fix:** Check the status flag and clear it (device-specific):
```c
void ADC_IRQHandler(void) {
    if (ADC1->SR & ADC_SR_EOC) {
        uint16_t val = (uint16_t)ADC1->DR;
        Base_t xWoken = pdFALSE;
        xQueueSendFromISR(adcQueue, &val, &xWoken);
        sampleCount++;
        portYIELD_FROM_ISR(xWoken);
    }
    // clear EOC per the reference manual (often implicit DR read, or write SR_ICLR)
}
```

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` (blocking API) called from ISR | Fatal — kernel corruption / hang |
| 2 | NVIC priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | Fatal — ISR may not call any kernel API |
| 3 | Queue created with `sizeof(uint32_t)` but 16-bit items sent | Data corruption |
| 4 | Binary semaphore used as mutex | Priority inversion / deadlock |
| 5 | `sampleCount` shared ISR↔task without critical section / `volatile` | Race, lost updates, stale reads |
| 6 | 64-word task stack with 64-byte buffer + `sprintf` | Stack overflow |
| 7 | ADC interrupt flag never cleared | Interrupt storm |