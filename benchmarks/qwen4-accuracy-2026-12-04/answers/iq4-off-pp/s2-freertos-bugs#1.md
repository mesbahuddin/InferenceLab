# FreeRTOS Bug Analysis

## Bug 1: ISR calls non-`FromISR` API function

```c
xQueueSend(adcQueue, &val, portMAX_DELAY); // ← BUG
```

**Failure mode:** `xQueueSend()` is not safe to call from an interrupt. It attempts a blocking wait and does not yield correctly. This can corrupt the queue's internal state or hang the system.

**Fix:** Use `xQueueSendFromISR()`:
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## Bug 2: ISR priority exceeds maximum syscall interrupt priority

```c
NVIC_SetPriority(ADC_IRQn, 0); // ← BUG (numerically higher = more urgent on Cortex-M)
```

**Failure mode:** Priority **0** is *more* urgent than `configMAX_SYSCALL_INTERRUPT_PRIORITY` of **5**. On Cortex-M, lower number = higher urgency. Any FreeRTOS API called from an ISR with priority numerically below `configMAX_SYSCALL_INTERRUPT_PRIORITY` will corrupt kernel data structures because the critical sections in the kernel (which use priority 5 as a mask) cannot block this ISR.

**Fix:** Set the priority to 5 or higher (numerically):
```c
NVIC_SetPriority(ADC_IRQn, 5); // == configMAX_SYSCALL_INTERRUPT_PRIORITY
```

---

## Bug 3: Queue item size mismatch

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t)); // queue items are 4 bytes
// ...but ISR sends a uint16_t (2 bytes) and task receives into uint16_t
```

**Failure mode:** The queue allocates 4-byte slots. `xQueueSend` copies 4 bytes from `&val`, reading 2 bytes of stack garbage past the `uint16_t`. `xQueueReceive` writes 4 bytes into a 2-byte variable, corrupting adjacent stack memory (buffer overflow on `v`).

**Fix:** Make sizes consistent — either:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t)); // match the data type
```
or change `val` to `uint32_t`.

---

## Bug 4: Race condition on shared variable `sampleCount`

```c
// ISR:
sampleCount++;          // ← non-atomic read-modify-write (LDR/STR)

// Task:
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount); // reads concurrently
```

**Failure mode:** The task can be preempted mid-read of `sampleCount` by the ISR incrementing it, yielding a torn/stale value. On Cortex-M4, a 32-bit aligned load/store is atomic in isolation, but the *combination* of ISR write and task read without synchronization is still a data race (the task may see an inconsistent count relative to the queue item it just received).

**Fix:** Protect access with a critical section or read atomically:
```c
// In ProcessTask:
uint32_t count;
taskENTER_CRITICAL();
count = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, count);
```

---

## Bug 5: Insufficient task stack size

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL); // ← BUG
```

**Failure mode:** The stack parameter is in **words** (4 bytes each) = 256 bytes total. `ProcessTask` allocates a 64-byte `buf` on the stack, plus `sprintf` uses significant stack internally (often 100+ bytes for `%lu` formatting), plus FreeRTOS context-save overhead (~20 words). This will overflow the stack, corrupting adjacent memory and causing hard faults or unpredictable behavior.

**Fix:** Use a realistic stack size:
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL); // 1 KB — minimum safe for sprintf
```

---

## Bug 6: `sprintf` into fixed buffer without bounds checking

```c
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount); // ← unbounded
```

**Failure mode:** As `sampleCount` grows (e.g., >10 digits), the formatted string can exceed 64 bytes, overflowing `buf` and corrupting the stack. This is a classic buffer overflow.

**Fix:** Use `snprintf`:
```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, sampleCount);
```

---

## Summary Table

| # | Bug | Severity | Type |
|---|-----|----------|------|
| 1 | `xQueueSend` in ISR | Critical | API misuse |
| 2 | NVIC priority 0 < max-syscall priority 5 | Critical | Configuration |
| 3 | Queue size `uint32_t` vs data `uint16_t` | High | Type mismatch |
| 4 | Unsynchronized `sampleCount` access | Medium | Data race |
| 5 | Task stack = 64 words (too small) | Critical | Stack overflow |
| 6 | `sprintf` without bounds check | High | Buffer overflow |