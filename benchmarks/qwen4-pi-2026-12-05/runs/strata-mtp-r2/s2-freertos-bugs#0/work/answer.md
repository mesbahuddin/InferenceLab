# FreeRTOS Bug Report (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — FreeRTOS API called from an ISR without the `FromISR` variant

**Code:**

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);   // BUG
```

**Failure mode:**
`xQueueSend()` is the *task-level* API. It assumes it is running in a task context: it can block, it enters/exits the scheduler differently, and it does not defer interrupt handling. Calling it from an ISR corrupts the ready lists / scheduler state, and blocking (`portMAX_DELAY`) from an ISR is meaningless — there is no task context to block, so the kernel either hangs or crashes.

**Fix:** use the ISR-safe API with a block time of 0:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &woken);
    if (woken != pdFALSE) {
        portYIELD_FROM_ISR(woken);
    }
    sampleCount++;
}
```

---

## Bug 2 — ISR priority is above the maximum syscall interrupt priority

**Code:**

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:**
With `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, only interrupts with priority **numerically ≥ 5** (i.e. logically lower-or-equal priority) may call FreeRTOS API functions. Priority 0 preempts the kernel's critical sections, so if `ADC_IRQHandler` fires while the scheduler is manipulating a queue/ready list, the queue operation is not atomic w.r.t. the ISR and the data structures get corrupted (or a task is unblocked from an "illegal" context). Even with the `FromISR` call fixed, priority 0 is still illegal.

**Fix:**

```c
NVIC_SetPriority(ADC_IRQn, 5);   // or any value numerically >= 5
NVIC_EnableIRQ(ADC_IRQn);
```

(Rules 8/9 of the FreeRTOS Cortex-M port: interrupt priority must be ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY` and must be set while the interrupt is disabled / before enabling it.)

---

## Bug 3 — Queue item size mismatch (`uint32_t` queue, `uint16_t` items)

**Code:**

```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);          // writes 2 bytes

adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue stores 4-byte items

uint16_t v;
xQueueReceive(adcQueue, &v, ...);         // expects 4-byte item
```

**Failure mode:**
The queue is created with 4-byte items, but the sender passes a pointer to a 2-byte object. `xQueueCopyBack`/copy will read 4 bytes from the sender's 2-byte stack variable — reading past `val` (undefined behaviour) — and the receiver writes 4 bytes into a 2-byte variable `v`, **corrupting adjacent stack memory** in `ProcessTask`. The upper bytes of the received value will also be garbage.

**Fix (pick one and be consistent):**

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   // match the 16-bit sample
```

or make both endpoints 32-bit:

```c
uint32_t val = ADC1->DR;
...
uint32_t v;
```

---

## Bug 4 — `sampleCount` is not `volatile` and is shared between ISR and task without protection

**Code:**

```c
static uint32_t sampleCount;      // not volatile
...
sampleCount++;                   // ISR context
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);   // task context
```

**Failure mode:**
- Without `volatile`, the compiler is free to cache `sampleCount` in a register inside `ProcessTask`'s loop or reorder/eliminate the load, so the task may never observe ISR updates (and, worse, the `++` in the ISR can be miscompiled since the compiler sees no volatile access).
- Even with `volatile`, a plain 32-bit aligned read on Cortex-M4 is atomic, but that's only guaranteed by the hardware alignment rules, not by the C standard, and the pattern doesn't survive refactoring (e.g., if the counter were ever incremented from more than one context).

**Fix:**

```c
static volatile uint32_t sampleCount;
```

and, if strict correctness must be guaranteed for all compilers/targets (or the counter may be updated from task context too), snapshot it atomically in the task:

```c
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, total);
```

---

## Bug 5 — Task stack far too small (64 words with `sprintf` and a 64-byte buffer)

**Code:**

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

with:

```c
uint16_t v; char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:**
Stack depth is in **words** (4 bytes each on Cortex-M), so the task gets 256 bytes. `buf` alone is 64 bytes; `sprintf` with `%u`/`%lu` formatting consumes a large amount of stack (printf-family functions commonly need 100–300+ bytes), plus the call to `SPI_Write` adds its own frame and any interrupts nesting on this stack. This will overflow the stack, silently corrupting the next stack region (often another task's TCB/stack or the scheduler's data) — classic "works until it crashes randomly".

**Fix:** size the stack properly and avoid the heavy `sprintf` if possible:

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);   // 1 KiB, tune + verify with uxTaskGetStackHighWaterMark()
```

Better: replace `sprintf` with a small manual formatter (e.g., `snprintf` if the toolchain's is lightweight, or integer-to-string by hand) to bound stack usage.

---

## Bug 6 — Binary semaphore used as a mutual-exclusion lock (no priority inheritance)

**Code:**

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
```

**Failure mode:**
A binary semaphore has **no priority-inheritance protocol**. If (when more tasks are added) a low-priority task holds the SPI lock and a high-priority task blocks on it, intermediate-priority tasks can preempt the holder, producing unbounded priority inversion on a shared bus. Also, an empty binary semaphore created with `xSemaphoreCreateBinary()` starts unavailable and must be "given" once before the first `take` succeeds — the current code relies on `ProcessTask` giving it back, which happens to work for a single task, but the idiom is fragile (e.g., if `SPI_Write` ever failed before the `give`, the lock would be lost forever — note the `give` is not unconditional in error paths).

**Fix:**

```c
spiLock = xSemaphoreCreateMutex();   // priority-inheriting mutex, "available" when created
```

(Mutexes cannot be used from ISRs — fine here since only `ProcessTask` takes it. Ensure the `give` runs on all paths after the SPI transfer, including error paths.)

---

## Minor observations (not fatal, worth fixing)

- **`sampleCount++` happens after the queue send**, so the consumer may format "total=" one sample behind. Increment before the send if the count must include the current sample.
- **No error checking on `xQueueCreate` / `xSemaphoreCreateBinary` / `xTaskCreate`** — they can return `NULL` under low heap; a `NULL` handle then causes hard faults later. Check all return values (and consider `vApplicationMallocFailedHook`).
- **ADC end-of-conversion flag**: after reading `ADC1->DR`, the EOC/status flag usually must be cleared, otherwise the IRQ may re-fire immediately (or never), depending on the ADC peripheral configuration. Verify the peripheral-specific clear sequence.
- `xQueueSend(adcQueue, &val, portMAX_DELAY)` in the ISR also means "block forever if full" — with the `FromISR` fix (Bug 1) a full queue would drop samples; if dropping is unacceptable, count overruns or enlarge the queue / raise the ISR rate handling.

---

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend()` in ISR instead of `xQueueSendFromISR()` with `portMAX_DELAY` | Critical |
| 2 | ISR priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | Critical |
| 3 | Queue created with `sizeof(uint32_t)` but 16-bit values sent/received → stack corruption | Critical |
| 4 | `sampleCount` shared ISR/task without `volatile` / critical section | High |
| 5 | Task stack 64 words with `sprintf` + `char buf[64]` → stack overflow | Critical |
| 6 | Binary semaphore instead of mutex for SPI lock → priority inversion risk | Medium |