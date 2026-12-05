# FreeRTOS Bug Analysis — Cortex-M4

## Bug 1: Queue item size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // allocates 4 bytes/slot
// ...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, portMAX_DELAY);       // copies 2 bytes from a uint16_t
```

**Failure mode:** `xQueueReceive` reads 4 bytes per item but only 2 were meaningfully written. The upper two bytes are whatever the queue buffer held previously — garbage data. The consumer sees corrupted values and the first item read may contain stale memory.

**Fix:** Make them match:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

---

## Bug 2: `xQueueSend` called from an ISR with `portMAX_DELAY`

```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);   // BUG
}
```

**Failure mode:** Blocking is illegal in interrupt context. If the queue is full, `xQueueSend` enters a blocked-state / yield path that assumes task context (valid stack frame, current TCB). This corrupts the scheduler state or hard-faults.

**Fix:** Use the ISR variant with zero timeout:
```c
xQueueSendFromISR(adcQueue, &val, NULL);
// If you need to wake a higher-priority task waiting on the queue:
BaseType_t woken;
xQueueSendFromISR(adcQueue, &val, &woken);
if (woken) portYIELD_FROM_ISR();
```

---

## Bug 3: ADC interrupt priority is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
#define configMAX_SYSCALL_INTERRUPT_PRIORITY  5
NVIC_SetPriority(ADC_IRQn, 0);   // priority 0 = numerically higher / more urgent than 5
```

**Failure mode:** On Cortex-M, a *lower* number means *higher* urgency. Any interrupt with priority number **below** `configMAX_SYSCALL_INTERRUPT_PRIORITY` (i.e., more urgent) is **not allowed** to call any FreeRTOS API — the kernel's critical sections use `PRIMASK`/`BASEPRI` at level 5, which cannot mask interrupts at priority 0–4. If such an ISR preempts a kernel data-structure update, the queue/semaphore internals are corrupted → hard fault or silent data corruption.

**Fix:** Set the priority numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`:
```c
NVIC_SetPriority(ADC_IRQn, 5);   // or any value ≥ 5
```

---

## Bug 4: `sampleCount` is not protected against concurrent access

```c
// ISR context:
sampleCount++;

// Task context (ProcessTask):
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);   // read while ISR may fire mid-read
```

**Failure mode:** On Cortex-M4 a 32-bit aligned load/store is atomic at the bus level, but `sampleCount++` in the ISR is a read-modify-write. If the task reads `sampleCount` between the ISR's load and store (or vice-versa), the task sees a stale or torn value. This is a data race.

**Fix:** Guard access with a critical section in both contexts:
```c
// In ISR (after fixing priority):
taskENTER_CRITICAL_FROM_ISR();
sampleCount++;
taskEXIT_CRITICAL_FROM_ISR();

// In task:
uint32_t snapshot;
taskENTER_CRITICAL();
snapshot = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, snapshot);
```

---

## Bug 5: `spiLock` created as a binary semaphore — mutual exclusion is broken

```c
spiLock = xSemaphoreCreateBinary();   // initial state: EMPTY (unavailable)
```

**Failure mode:** A binary semaphore starts **empty**. The first call to `xSemaphoreTake(spiLock, portMAX_DELAY)` in `ProcessTask` blocks forever because nothing ever "gives" the semaphore first. Even if you gave it once to start, a binary semaphore has no ownership concept — after one take/give cycle it can be taken by another task while the original holder still believes it owns the SPI bus.

**Fix:** Use a mutex (which provides priority inheritance and starts *available*):
```c
spiLock = xSemaphoreCreateMutex();
```

---

## Bug 6: `sprintf` with `%lu` for `uint32_t`

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
//                                     ^^^ uint16_t promoted to int — OK for %u? No.
//                                          ^^^ uint32_t is `unsigned long` on some toolchains, `unsigned int` on others
```

**Failure mode:** On ARM Cortex-M (AAPCS / newlib), `uint32_t` is typically `unsigned long`, so `%lu` may work — but it's not guaranteed. More critically, `%u` expects `unsigned int` while `v` is `uint16_t` promoted to `int`. If the value ever exceeds 32767 (signed overflow territory) or the toolchain treats them differently, you get garbage output.

**Fix:** Use portable format macros from `<inttypes.h>`:
```c
#include <inttypes.h>
sprintf(buf, "ADC=%" PRIu16 " total=%" PRIu32 "\r\n", v, sampleCount);
```

---

## Bug 7: `ProcessTask` stack size is likely too small (64 words)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** The stack must hold: the local variable `buf[64]` (64 bytes = 16 words on a 32-bit system), plus saved registers, plus everything called by `sprintf` (which internally uses significant stack for formatting — often 100+ words with newlib). With only 64 words total, `sprintf` overflows the stack → corrupts adjacent memory or triggers a hard fault.

**Fix:** Increase to a safe size:
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // 256 words = 1 KB
```

---

## Summary Table

| # | Bug | Severity | Context |
|---|-----|----------|---------|
| 1 | Queue item size mismatch (4 vs 2) | Data corruption | Init |
| 2 | `xQueueSend` with blocking in ISR | Hard fault / crash | ISR |
| 3 | ADC priority 0 < configMAX_SYSCALL_INTERRUPT_PRIORITY 5 | Kernel corruption | Init |
| 4 | Unprotected shared variable `sampleCount` | Data race | ISR + Task |
| 5 | Binary semaphore used as mutex (starts empty, no ownership) | Deadlock / race | Init |
| 6 | Non-portable format specifiers | Wrong output | Task |
| 7 | Stack overflow (64 words with `sprintf`) | Hard fault | Task |