# FreeRTOS Bug Analysis (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — FreeRTOS API called from an interrupt that is *more urgent* than `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);   // priority 0 = MOST urgent
```

**Failure mode:** On Cortex-M, numerically lower = more urgent. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means only interrupts with priority **≥ 5** are masked by the kernel's critical sections and may legally call FreeRTOS API functions. The ADC ISR runs at priority **0**, so `xQueueSend()` can execute while the kernel is in the middle of a critical section (e.g. while a list is being manipulated). FreeRTOS's masking cannot preempt priority 0, so kernel data structures can be corrupted — classic silent heap/list corruption, crashes, or asserts inside the kernel.

**Fix:** Set the ADC interrupt to a priority at or below the kernel-safe threshold, and use the `FromISR` API:

```c
NVIC_SetPriority(ADC_IRQn, 5);   // 5 or numerically higher (less urgent)
NVIC_EnableIRQ(ADC_IRQn);
```

Also verify ` NVIC_PRIORITYGROUP_x ` grouping so that pre-emption and sub-priority splitting are consistent with `configMAX_SYSCALL_INTERRUPT_PRIORITY` (it is written as the *physical* priority value, so grouping must give it enough implementation bits).

---

## Bug 2 — `portMAX_DELAY` timeout inside an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // in ADC_IRQHandler
```

**Failure mode:** An ISR can never block. A `portMAX_DELAY` timeout in interrupt context is illegal: if the queue is full, the kernel would try to block a task that isn't running, hanging or corrupting the scheduler. ISR calls must always pass a timeout of `0`.

**Fix:** Use the `FromISR` variant with `0` and request a yield if a task was woken:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;
    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
        // queue full: drop sample or count overflow (ISR must not block)
    }
    taskENTER_CRITICAL();
    sampleCount++;
    taskEXIT_CRITICAL();
    portYIELD_FROM_ISR(woken);
}
```

---

## Bug 3 — Queue item size / payload type mismatch → stack corruption

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // 4-byte items
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                 // sends a uint16_t
xQueueReceive(adcQueue, &v, ...);                // v is uint16_t
```

**Failure mode:** The queue copies `sizeof(uint32_t)` = 4 bytes from `&val` (a 2-byte stack variable → reads 2 bytes past `val`) and writes 4 bytes into `&v` (a 2-byte variable → **overwrites 2 bytes of `ProcessTask`'s stack**). This is memory corruption with undefined behavior.

**Fix:** Make all three sizes agree:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   // or keep 32-bit and use uint32_t everywhere
uint16_t val = (uint16_t)ADC1->DR;               // sender type matches item size
```

---

## Bug 4 — `sampleCount` is shared between ISR and task without `volatile` or synchronization

```c
static uint32_t sampleCount;      // not volatile
ADC_IRQHandler: sampleCount++;    // writer
ProcessTask:    sprintf(... sampleCount);  // reader
```

**Failure mode:** The compiler doesn't know `sampleCount` can change asynchronously; the read in `ProcessTask` can be optimized/cached, and the non-atomic read-modify-write is unprotected. At minimum this is UB (data race, missing `volatile`); if any other context ever wrote it, the `++` could lose counts.

**Fix:** Make it `volatile` and update it under a critical section (or read a snapshot under a critical section):

```c
static volatile uint32_t sampleCount;

// ISR:
taskENTER_CRITICAL();
sampleCount++;
taskEXIT_CRITICAL();

// Task (snapshot before formatting):
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
```

---

## Bug 5 — Task stack size 64 words is far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** 64 *words* ≈ 256 bytes. `ProcessTask` uses a `char buf[64]` plus `sprintf`, which on typical newlib toolchains consumes a few hundred bytes of stack by itself, plus FreeRTOS context overhead. Result: stack overflow → corruption of adjacent memory, hard fault.

**Fix:** Give the task a realistically sized stack and check for creation failure:

```c
if (xTaskCreate(ProcessTask, "proc", 256 /* words, tune to need */, NULL, 2, NULL) != pdPASS) {
    // handle error
}
```

---

## Bug 6 — `sprintf` format / type mismatch and unchecked output

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** `v` is `uint16_t` (promoted to `int`, printed with `%u` — technically mismatched), `sampleCount` is `uint32_t` printed with `%lu`. Also `sprintf` is unbounded into a 64-byte buffer; combined with Bug 5 this easily overflows both buffer and stack. And `SPI_Write(buf, strlen(buf))` truncates anything containing embedded NULs (minor here).

**Fix:** Use exact-width casts and prefer the bounded variant:

```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
         (unsigned)v, (unsigned long)sampleCount);
```

---

## Minor / robustness notes

- **Queue overflow policy:** the ISR silently loses samples when the queue fills; count overflows explicitly if that matters.
- **Semaphore usage is correct in the task** (`xSemaphoreTake/Give` on `spiLock` is fine since `ProcessTask` is a task); just be aware that if an ISR ever needed this lock it would require the `FromISR` variants.
- **Kernel safety asserts:** enable `configASSERT()` so violations like Bugs 1/2 are caught in development instead of corrupting memory in the field.

## Summary

| # | Bug | Severity |
|---|-----|----------|
| 1 | API call from priority-0 ISR (above `configMAX_SYSCALL_INTERRUPT_PRIORITY`) | Critical — kernel corruption |
| 2 | `portMAX_DELAY` timeout in ISR | Critical — illegal blocking |
| 3 | Queue item size (4) vs payload type (2) | Critical — stack corruption |
| 4 | Shared counter without `volatile`/critical section | High — UB / race |
| 5 | 64-word task stack with `sprintf` | High — stack overflow |
| 6 | Unchecked/loose `sprintf` formatting | Medium |