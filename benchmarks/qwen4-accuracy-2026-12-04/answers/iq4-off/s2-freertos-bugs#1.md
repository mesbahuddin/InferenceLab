# FreeRTOS Bug Analysis

## Bug 1: ISR calls non-`FromISR` API function

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);  // ← WRONG in ISR
```

**Failure mode:** `xQueueSend` is not ISR-safe. It will corrupt internal queue structures or trigger a configASSERT crash because it attempts blocking logic and context-switch operations that are illegal from interrupt context.

**Fix:**
```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

---

## Bug 2: Queue item size mismatch (16-bit value written into 32-bit slot)

```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);   // val is 16 bits
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // queue expects 32-bit items
```

**Failure mode:** The queue copies 4 bytes from `&val`, but `val` is only 2 bytes. The upper 2 bytes read from the stack are garbage. The consumer receives corrupted data.

**Fix (choose one):**
```c
// Option A: Make queue item size match
adcQueue = xQueueCreate(16, sizeof(uint16_t));

// Option B: Use a 32-bit variable in the ISR
uint32_t val = ADC1->DR;
```

---

## Bug 3: ADC interrupt priority too high (numerically lower than threshold)

```c
NVIC_SetPriority(ADC_IRQn, 0);  // priority 0 — numerically HIGHER than threshold 5
```

**Failure mode:** On Cortex-M, lower number = higher priority. Any interrupt with a numerically lower priority value than `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) is *above* the FreeRTOS critical section mask. If the scheduler is in a critical section and this ISR fires, it can corrupt kernel data structures, and `FromISR` API calls are explicitly forbidden for these interrupts.

**Fix:**
```c
NVIC_SetPriority(ADC_IRQn, 5);  // or any value >= 5
```

---

## Bug 4: `sampleCount` is not volatile and accessed from both ISR and task without protection

```c
static uint32_t sampleCount;       // no volatile
// ISR:  sampleCount++;
// Task: sprintf(..., sampleCount);
```

**Failure mode:**
1. Without `volatile`, the compiler may cache `sampleCount` in a register inside `ProcessTask`, never seeing ISR updates.
2. Even with `volatile`, `sampleCount++` is a read-modify-write (3 instructions). If the ISR fires between the task's load and store of `sampleCount` (e.g., during `sprintf`), the increment is lost.

**Fix:**
```c
static volatile uint32_t sampleCount;

// In the task, protect the read:
UBaseType_t sr = taskENTER_CRITICAL_FROM_ISR(); // or use taskENTER_CRITICAL()
uint32_t local = sampleCount;
taskEXIT_CRITICAL(sr);
sprintf(buf, "ADC=%u total=%lu\r\n", v, local);
```

---

## Bug 5: Task stack overflow (64 words is far too small)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** `ProcessTask` declares `char buf[64]` (64 bytes = 16 words on 32-bit), plus `v`, `arg`, saved registers, and the overhead of `sprintf` (which itself uses significant stack for formatting). 64 words (256 bytes) will overflow, corrupting adjacent memory silently or triggering a stack overflow hook.

**Fix:**
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // or larger, verify with uxTaskGetStackHighWaterMark()
```

---

## Bug 6: `sprintf` used instead of `snprintf` (no bounds checking)

```c
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** While the format string is unlikely to exceed 64 bytes with reasonable values, `sprintf` has no bounds protection. If `sampleCount` grows large or the format changes, buffer overflow corrupts the stack. Additionally, `sprintf` on many embedded toolchains pulls in heavy, non-reentrant library code.

**Fix:**
```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, sampleCount);
```

---

## Summary Table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` in ISR (not `FromISR`) | Critical — crash/corruption |
| 2 | 16-bit value into 32-bit queue slot | Critical — data corruption |
| 3 | NVIC priority 0 < threshold 5 | Critical — kernel corruption |
| 4 | `sampleCount` not volatile / unprotected | High — race condition |
| 5 | Task stack = 64 words | High — stack overflow |
| 6 | `sprintf` without bounds | Medium — potential overflow |