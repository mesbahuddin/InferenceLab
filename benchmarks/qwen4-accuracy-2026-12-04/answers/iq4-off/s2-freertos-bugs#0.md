# FreeRTOS Bug Analysis — 9 Bugs Found

---

## Bug 1 — ISR calls non-`FromISR` API function

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // ← BUG
```

**Failure mode:** `xQueueSend` contains an `assert` that checks it is **not** being called from an interrupt. Even if asserts are compiled out, the internal critical section uses `portENTER_CRITICAL`, which masks interrupts globally rather than using `BASEPRI`. This corrupts the scheduler state and can cause hard faults or deadlocks.

**Fix:**
```c
 BaseType_t xHigherPriorityTaskWoken = pdFALSE;
 xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
 portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## Bug 2 — `portMAX_DELAY` used inside an ISR

**Failure mode:** `portMAX_DELAY` means "block forever." An ISR must **never** block — it would stall the entire interrupt system. If the queue is full, the ISR hangs.

**Fix:** Use a zero timeout (non-blocking) in the ISR:
```c
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
// drop sample if queue is full
```

---

## Bug 3 — ADC interrupt priority is above the FreeRTOS ceiling

```c
NVIC_SetPriority(ADC_IRQn, 0);   // priority 0 = highest
```

`configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`. Any interrupt with a **numerically lower** value (higher urgency) than 5 is **not allowed** to call any FreeRTOS `FromISR` API. Doing so corrupts kernel data structures because the kernel's critical sections (which use `BASEPRI = 5`) cannot mask this interrupt.

**Failure mode:** Race condition on FreeRTOS internal lists → memory corruption → hard fault or silent data loss.

**Fix:**
```c
NVIC_SetPriority(ADC_IRQn, 5);   // at or below the ceiling
```

---

## Bug 4 — Queue item size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // queue items are 4 bytes
// ...
uint16_t val = ADC1->DR;
xQueueSendFromISR(adcQueue, &val, ...);          // sending a 2-byte value
```

**Failure mode:** The queue copies 4 bytes from a 2-byte stack variable. The upper 2 bytes are **uninitialized garbage**. The consumer reads a corrupted 16-bit value (or, if later changed to `uint32_t`, only half the value is written).

**Fix:**
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

---

## Bug 5 — `sampleCount` is not protected against concurrent access

```c
// ISR context:
sampleCount++;

// Task context:
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** `sampleCount++` is a non-atomic read-modify-write. If the ISR fires while the task is reading `sampleCount`, the task can see a torn/stale value. (On Cortex-M4 aligned 32-bit reads are atomic, but the *increment* in the ISR can race with the *read* in the task if the compiler reorders or caches the variable.)

**Fix:** Declare it `volatile` at minimum, and protect with a critical section or read it atomically:
```c
static volatile uint32_t sampleCount;

// In ISR — safe (only writer):
sampleCount++;

// In task:
uint32_t snapshot;
taskENTER_CRITICAL();
snapshot = sampleCount;
taskEXIT_CRITICAL();
```

---

## Bug 6 — Task stack is far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

The third argument is stack depth in **words** (4 bytes each) = **256 bytes**. The task has:
- `char buf[64]` — 64 bytes
- `sprintf` internals — can easily consume 80–150 bytes on Cortex-M4 (newlib)
- Saved registers, local variables, FreeRTOS TCB overhead

**Failure mode:** Stack overflow → corrupts the adjacent TCB or other task's stack → random crashes, corrupted data, or hard fault.

**Fix:**
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // ≥ 1 KiB
```

---

## Bug 7 — Binary semaphore used as a mutex (no priority inheritance)

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** If a high-priority task holds `spiLock` and a medium-priority task preempts it, the high-priority task is **inverted** — the medium-priority task indirectly blocks the high-priority task from getting the SPI bus. This is the classic **priority inversion** / **deadlock** scenario.

**Fix:**
```c
spiLock = xSemaphoreCreateMutex();
```

---

## Bug 8 — No ADC interrupt flag cleared

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    // ... no EOI / flag clear
}
```

**Failure mode:** On STM32 (and most Cortex-M4 peripherals), the EOC (end-of-conversion) flag is not automatically cleared by reading `DR`. The ISR will **re-enter immediately** after returning, creating an infinite interrupt storm that starves all tasks.

**Fix:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ADC1->SR = ~ADC_FLAG_EOC;   // clear the interrupt flag
    // ... rest of ISR
}
```

---

## Bug 9 — `sampleCount++` placed after a potentially blocking call

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);  // (if queue full, hangs)
    sampleCount++;                                // never reached if blocked
}
```

Even after fixing Bug 2 (zero timeout), if the queue is full the send fails and `sampleCount` still increments — counting a sample that was **dropped**. The count no longer reflects successfully delivered samples.

**Fix:** Only increment on success:
```c
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) == pdPASS) {
    sampleCount++;
}
```

---

## Summary Table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` in ISR (not `FromISR`) | **Critical** |
| 2 | `portMAX_DELAY` in ISR | **Critical** |
| 3 | NVIC priority 0 < ceiling 5 | **Critical** |
| 4 | Queue item size `uint32_t` vs `uint16_t` data | **High** |
| 5 | `sampleCount` unprotected / not `volatile` | **Medium** |
| 6 | Task stack = 64 words (too small) | **High** |
| 7 | Binary semaphore instead of mutex | **Medium** |
| 8 | ADC interrupt flag never cleared | **Critical** |
| 9 | `sampleCount` incremented unconditionally | **Low** |