# FreeRTOS Bug Analysis (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — ISR calls the non-ISR API `xQueueSend()`

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // WRONG: called from an ISR
```

**Failure mode:** Inside an ISR you must use the `*FromISR` variants
(`xQueueSendFromISR()`), passing a `BaseType_t *xHigherPriorityTaskWoken`, and then
`portYIELD_FROM_ISR()` so that a task woken by the send runs before the ISR exits.
`xQueueSend()` assumes it is called from task context: it tries to block the *current*
context and manipulate scheduler lists that are not safe to touch from interrupt
context. The result is undefined behaviour — corrupted queue state, a "blocked" ISR,
or a hard fault.

**Fix:**

```c
BaseType_t xWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xWoken) != pdTRUE) {
    // queue full / send failed — drop the sample or count an overflow
}
portYIELD_FROM_ISR(xWoken);
```

---

## Bug 2 — `portMAX_DELAY` as the timeout inside the ISR

Even with `xQueueSendFromISR`, a timeout of `portMAX_DELAY` is wrong: an ISR cannot
block. If the 16-deep queue is full (the producer is fast, the consumer is slow on SPI),
the ISR would be expected to block forever — impossible in interrupt context, and
FreeRTOS will trip a `configASSERT` or corrupt state.

**Failure mode:** Queue full (ADC faster than the SPI writer drains it) → ISR blocks
asserts/UB, samples lost, system hangs.

**Fix:** Use a zero timeout in the ISR and handle the failure:

```c
if (xQueueSendFromISR(adcQueue, &val, &xWoken) != pdTRUE) {
    overflowCount++;   // or drop the sample
}
```

(A `0` timeout is the correct ISR idiom; blocking belongs in task context only.)

---

## Bug 3 — ADC interrupt priority 0 is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);   // priority 0 = highest
NVIC_EnableIRQ(ADC_IRQn);
```

**Failure mode:** On Cortex-M with FreeRTOS, any interrupt whose *numerical* priority is
below `configMAX_SYSCALL_INTERRUPT_PRIORITY` (here 0–4) **must never call any FreeRTOS
API**, not even the `FromISR` functions, because FreeRTOS only masks interrupts at
priority 5 and above (via BASEPRI) to protect kernel data structures. Priority 0 is
never masked, so a kernel call from this ISR can race with a task being interrupted
mid-API → corrupted queue/list pointers, scheduler crashes. This also breaks
`configASSERT()` checks inside FreeRTOS.

**Fix:** Set the priority numerically ≥ 5 (higher number = lower urgency):

```c
NVIC_SetPriority(ADC_IRQn, 5);   // or anything >= configMAX_SYSCALL_INTERRUPT_PRIORITY
NVIC_EnableIRQ(ADC_IRQn);
```

---

## Bug 4 — Queue item size mismatch (queue of `uint32_t`, sender passes `uint16_t*`)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);   // copies 4 bytes from a 2-byte object
```

**Failure mode:** `xQueueSend` copies `sizeof(uint32_t) = 4` bytes starting at `&val`,
reading 2 bytes past the `uint16_t` — uninitialized/garbage stack memory lands in the
upper half of every queued sample. On the receive side, `xQueueReceive(adcQueue, &v, ...)`
with `uint16_t v` then copies only 2 bytes back, but the source slot holds garbage in
its upper half; depending on which half the copy grabs, samples are silently corrupted.
It is also technically an out-of-bounds read.

**Fix:** Make the sizes agree:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   // matches the ADC value type
```

or keep `uint32_t` and send a `uint32_t` variable.

---

## Bug 5 — `sampleCount` shared between ISR and task without protection, and not `volatile`

```c
static uint32_t sampleCount;     // modified in ISR, read in task
sampleCount++;                   // ISR
sprintf(buf, "... total=%lu ...", sampleCount);  // task
```

**Failure mode:**
- Not declared `volatile`: with optimisation the compiler may cache/hoist the read,
  so `ProcessTask` can print a stale count forever.
- The value read by the task races with the ISR increment — the printed count can be
  inconsistent with the sample being processed (off-by-one relative to the queue), and
  if the compiler ever uses a read-modify-write form of the increment elsewhere, updates
  can be lost.

**Fix:** Declare it `volatile` (or `_Atomic`), and read it once under a short critical
section so the printed value is coherent:

```c
static volatile uint32_t sampleCount;

uint32_t n;
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, n);
```

(A cleaner alternative: have the ISR increment `sampleCount` and put it in the queue
item, avoiding the shared variable entirely.)

---

## Bug 6 — Task stack of 64 words is far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);   // 64 words = 256 bytes
```

**Failure mode:** `ProcessTask` has `char buf[64]` on the stack, plus `sprintf`
(non-trivial stack usage; newlib's `vfprintf` can use 100+ bytes), plus saved registers
and FreeRTOS frame. 256 bytes will overflow → memory corruption, and with stack
overflow checking enabled a hard fault / `configASSERT`. This is a latent crash that
may only trigger once the formatted string gets long.

**Fix:** Give the task a realistic stack and enable overflow checking:

```c
#define configCHECK_FOR_STACK_OVERFLOW 2
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // ≥ 1 KiB is safer
```

---

## Bug 7 — Binary semaphore used as a mutex (design bug)

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** In this snippet only one task takes `spiLock`, so it works today, but a
binary semaphore has no *owner*: any task can `give` it, and a `give` can wake an
unrelated task. As soon as a second task uses the SPI bus (or an error path gives the
semaphore twice), mutual exclusion silently breaks. It also inherits no priority, so a
priority-inversion hazard appears the moment a low-priority task holds it.

**Fix:** Use a mutex:

```c
spiLock = xMutexCreateMutex();      // or xSemaphoreCreateMutex()
```

A mutex is ownership-safe (only the holder may give it) and supports priority
inheritance, preventing priority inversion. (Note: mutexes cannot be used from ISRs —
fine here since only the task touches it.)

---

## Minor issues / hardening

1. **Return value of `xQueueReceive` is checked, but the send failure is ignored** — the
   ISR should count/handle drops (covered in Bug 2's fix).
2. **`SPI_Write` must be non-blocking or ISR-safe**: `ProcessTask` blocks on SPI while
   holding `spiLock`; if `SPI_Write` ever blocks on a resource guarded at priority < 5,
   that becomes a new inversion. Keep SPI driver calls out of any interrupt below
   priority 5.
3. **No `configASSERT` definition** shown — define
   `void configASSERT(uint32_t x){ if(x) while(1); }` (or hook it) so the priority/API
   misuse in Bugs 1–3 is caught in debug builds instead of corrupting memory.

---

## Corrected code

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;          // also: clear the ADC EOC/interrupt flag here
    BaseType_t xWoken = pdFALSE;

    if (xQueueSendFromISR(adcQueue, &val, &xWoken) != pdTRUE) {
        /* queue full: drop sample, count overflow */
    }
    sampleCount++;
    portYIELD_FROM_ISR(xWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            uint32_t n;
            taskENTER_CRITICAL();
            n = sampleCount;
            taskEXIT_CRITICAL();
            sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)n);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateMutex();            // owner-safe, priority-inheriting
    adcQueue = xQueueCreate(16, sizeof(uint16_t)); // matches the item type
    NVIC_SetPriority(ADC_IRQn, 5);                 // >= configMAX_SYSCALL_INTERRUPT_PRIORITY
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;);
}
```

**Summary table**

| # | Bug | Consequence |
|---|-----|-------------|
| 1 | `xQueueSend()` in ISR instead of `xQueueSendFromISR()` | Scheduler/queue corruption, UB |
| 2 | `portMAX_DELAY` timeout in ISR | Blocks in interrupt context when queue is full → hang/assert |
| 3 | `NVIC_SetPriority(ADC_IRQn, 0)` < max-syscall priority 5 | Kernel API called from unmasked interrupt → data races, crashes |
| 4 | Queue created with `sizeof(uint32_t)`, sender passes `uint16_t*` | Out-of-bounds read / garbage in every sample |
| 5 | `sampleCount` shared, not volatile, unprotected | Stale/torn count printed |
| 6 | Task stack 64 words with 64-byte `buf` + `sprintf` | Stack overflow |
| 7 | Binary semaphore used as mutex | No ownership / priority inversion once a 2nd user appears |