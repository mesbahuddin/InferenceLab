# FreeRTOS Bug Analysis

Config: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`. On Cortex-M, lower
numeric value = higher urgency, so only interrupts with **numeric priority ≥ 5**
are "below" the max syscall priority and may safely interact with the kernel.

---

## Bug 1 — ISR priority is too high (0) to call any FreeRTOS API

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means the kernel is
not safe against interrupts of priority 0–4. `xQueueSend()` enters critical
sections (`portENTER_CRITICAL` masks up to priority 5), but a priority-0 ADC IRQ
can still preempt the kernel *while it is inside a critical section or updating a
list*. This corrupts kernel lists / can wake the wrong task, causing hangs or
data corruption. FreeRTOS's `configASSERT` explicitly forbids API calls from
priorities above the max syscall priority.

**Fix:** set the ADC interrupt priority to 5 or numerically larger:

```c
NVIC_SetPriority(ADC_IRQn, 5);   // any value >= configMAX_SYSCALL_INTERRUPT_PRIORITY
NVIC_EnableIRQ(ADC_IRQn);
```

---

## Bug 2 — `xQueueSend()` called from an ISR; must use the FromISR variant

```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** `xQueueSend()` is the *task* version. Inside an ISR with
`portMAX_DELAY` it will block forever (and its yield logic is invalid in an
interrupt context — it can trigger a context switch at the wrong time or spin).
Tasks woken by an ISR must be handled with the `FromISR` API plus
`portYIELD_FROM_ISR`.

**Fix:**

```c
void ADC_IRQHandler(void) {
    BaseType_t woken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdTRUE) {
        /* queue full: drop sample or count an overrun */
    }
    ...
    portYIELD_FROM_ISR(woken);
}
```

---

## Bug 3 — Queue item type mismatch: queue of `uint32_t`, data of `uint16_t`

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue slots are 4 bytes
...
uint16_t val;                                    // sender's object is 2 bytes
xQueueSend(adcQueue, &val, ...);                 // copies 4 bytes from &val
...
uint16_t v;
xQueueReceive(adcQueue, &v, ...);                // copies 4 bytes into &v
```

**Failure mode:** `xQueueSend` copies `sizeof(uint32_t)` = 4 bytes from `&val`,
reading 2 bytes past the `uint16_t` (garbage/uninitialized). Worse,
`xQueueReceive` writes 4 bytes into the 2-byte stack object `v`, **overflowing
`v` and corrupting the adjacent stack** (can clobber other locals or the link
frame). At best, values are garbage; at worst, stack corruption.

**Fix:** make the types consistent:

```c
uint32_t val;
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // send uint32_t val
...
uint32_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY);
```

(or change the queue to `sizeof(uint16_t)` and keep 16-bit everywhere).

---

## Bug 4 — Binary semaphore is never given → first `xSemaphoreTake` deadlocks

```c
spiLock = xSemaphoreCreateBinary();   // created in EMPTY state
...
xSemaphoreTake(spiLock, portMAX_DELAY);
```

**Failure mode:** `xSemaphoreCreateBinary()` starts *empty*. Nothing ever calls
`xSemaphoreGive(spiLock)`, so `ProcessTask` blocks on the very first take and
the system hangs forever (nothing else ever gives it).

**Fix:** give the semaphore after creation (or use a counting/mutex semaphore):

```c
spiLock = xSemaphoreCreateBinary();
configASSERT(spiLock != NULL);
xSemaphoreGive(spiLock);              // start "available"
```

---

## Bug 5 — `sampleCount` shared between ISR and task with no protection, not `volatile`

```c
static uint32_t sampleCount;
void ADC_IRQHandler(void) { ...; sampleCount++; }        // ISR writes
ProcessTask: sprintf(..., "%lu", sampleCount);            // task reads
```

**Failure mode:**
- Not `volatile`: the compiler may cache/hoist the read in `ProcessTask`, so it
  can never observe ISR updates (or `sprintf` reads a stale/optimized-away copy).
- Data race: although 32-bit aligned loads/stores are atomic on Cortex-M4, the
  counter is only safe here because the write happens *only* in the ISR while it
  cannot itself be preempted — but the read must still be protected if any task
  ever writes it too, and relying on that without a critical section is fragile.
  If the ISR fires mid-format, the value read is simply stale (acceptable for a
  statistic, but the pattern is wrong).

**Fix:**

```c
static volatile uint32_t sampleCount;

/* in ProcessTask, for an atomic snapshot: */
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)total);
```

(Incrementing in the ISR and only reading in the task is otherwise fine on a
single core, but `volatile` is mandatory; use a critical section if any task
also updates it.)

---

## Bug 6 — Task stack is far too small for `buf[64]` + `sprintf`

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** the third argument is in *words* (4 bytes each), so 64 words =
256 bytes total. The task declares `uint16_t v; char buf[64];` — `buf` alone is
64 bytes (25%), and `sprintf` (plus FreeRTOS internals, and on many toolchains
the library's own buffering) easily blows the remainder. Result: stack overflow
→ corrupted memory / hard fault. (Enable `configCHECK_FOR_STACK_OVERFLOW` and
watch for the failure.)

**Fix:** give the task a realistic stack:

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // 1 KB; size to your needs
```

---

## Bug 7 (minor) — printf format mismatch

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

`v` is `uint16_t` (promoted to `int`, passed as int, printed with `%u` — OK in
practice) and `sampleCount` is `uint32_t` which on ARM is typically
`unsigned int`, not `unsigned long`, so `%lu` is a format mismatch. Fix with
casts: `sprintf(buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)sampleCount);`

---

## Summary of fixes in one pass

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    BaseType_t woken = pdFALSE;
    uint32_t val = ADC1->DR;
    (void)xQueueSendFromISR(adcQueue, &val, &woken);
    sampleCount++;
    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg) {
    uint32_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;
            taskEXIT_CRITICAL();
            sprintf(buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)total);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    NVIC_SetPriorityGrouping(NVIC_PriorityGroup_4); // all bits preemption priority
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint32_t));
    configASSERT(spiLock && adcQueue);
    xSemaphoreGive(spiLock);              // binary semaphore starts empty!
    NVIC_SetPriority(ADC_IRQn, 5);        // must be >= configMAX_SYSCALL_INTERRUPT_PRIORITY
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // stack in words
    vTaskStartScheduler();
    for (;;);
}
```

**The two bugs that hang the system immediately:** priority-0 ISR calling kernel
APIs (Bug 1) and the never-given binary semaphore (Bug 4). The two that corrupt
memory: the 16/32-bit queue mismatch (Bug 3) and the undersized task stack
(Bug 6).