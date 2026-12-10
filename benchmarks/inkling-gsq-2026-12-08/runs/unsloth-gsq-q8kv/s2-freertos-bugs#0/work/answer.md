# Bugs in the FreeRTOS ADC → SPI example

Target: Cortex‑M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`.

## 1. `xQueueSend(..., portMAX_DELAY)` called from the interrupt handler

Failure mode: an ISR must never block. With `portMAX_DELAY` the handler waits
forever (or trips the kernel ASSERT) when the queue is full, so the ADC/system
hangs instead of dropping or handling the sample.

Fix: use the interrupt‑safe variant and never block:

```c
void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
        /* queue full: count/handle the dropped sample, e.g. dropCounter++ */
    }
    sampleCount++;
    if (xHigherPriorityTaskWoken == pdTRUE) {
        portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
    }
}
```

## 2. ADC ISR set to priority 0 — calls the kernel API illegally

Failure mode: with `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, interrupts with
priority numerically lower than 5 (i.e. 0–4, the highest‑urgency "fast"
interrupts) are not allowed to call FreeRTOS kernel API functions. `priority 0`
making the ISR wait to preempt everything (including the scheduler context
switch path) and letting it call `xQueueSendFromISR` is illegal — in a debug
build this trips an ASSERT; in a release build it corrupts kernel state.

Fix: lower the IRQ priority so it is numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`
(e.g. 5/6) before enabling it:

```c
NVIC_SetPriority(ADC_IRQn, 6);   /* must be >= 5, i.e. not a fast ISR */
NVIC_EnableIRQ(ADC_IRQn);
```

## 3. Queue item size does not match the data being queued

Failure mode: `xQueueCreate(16, sizeof(uint32_t))` allocates 4‑byte items, but
the handler sends a `uint16_t` and the task receives into a `uint16_t`. The
upper two bytes are uninitialized/garbage and the queue layout is wrong —
data integrity is violated.

Fix: use the actual payload size:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

## 4. `sampleCount` is shared between ISR and task without `volatile`/atomic safety

Failure mode: the handler increments it in the ISR while `ProcessTask` reads it
inside the `sprintf`. Without `volatile` the compiler may cache/reorder the read,
so the task prints stale or inconsistent numbers. Take the value into a local
copy under the semaphore if you want a consistent snapshot.

Fix:

```c
static volatile uint32_t sampleCount;

/* task side: */
uint32_t total = sampleCount;
sprintf(buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)total);
```

(On Cortex‑M a 32‑bit aligned read is a single `LDR`, but `volatile` is still
required for compiler correctness.)

## 5. Task stack size (64) is far too small for `sprintf` + `strlen` + `SPI_Write`

Failure mode: `xTaskCreate(ProcessTask, "proc", 64, ...)` gives only 64 words
(256 bytes) of stack — `sprintf` (itself potentially kilobytes of code), `strlen`,
and `SPI_Write` will blow it, causing stack corruption / Hard Fault.

Fix: allocate a realistic stack and avoid an unbounded `sprintf`, e.g.

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
```

with bounded formatting:

```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)total);
SPI_Write(buf, strlen(buf));
```

## 6. `sprintf` is unbounded and the `%lu`/`uint16_t` types are not pinned

Failure mode: unbounded `sprintf` can overflow `buf[64]` in pathological or
future formats; `%u`/`%lu` types are not guaranteed to match the actual argument
types (`uint16_t` promoted to `int`, `uint32_t` as `unsigned long` is platform‑dependent).

Fix: use `snprintf` with the buffer size and explicit casts (shown in #5).

## 7. Queue‑full / send failure is silently ignored

Failure mode: if the queue is full (or creation failed), samples are silently
dropped and `ProcessTask` never sees them; the task reports a live queue that is
actually stale. There is also no check that `xQueueCreate()`/`xSemaphoreCreateBinary()`
succeeded (they return `NULL` on failure), so the code may run with uninitialized
handles.

Fix: check creation results and the ISR send status, and count dropped samples:

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint16_t));
if ((spiLock == NULL) || (adcQueue == NULL)) {
    for (;;);   /* or handle the error */
}
```

and in the handler, record the oversized/full-queue event (see #1).

## 8. No context switch is requested after waking the waiting task

Failure mode: `xQueueSendFromISR` reports that `ProcessTask` was woken via
`xHigherPriorityTaskWoken`. Without calling `portYIELD_FROM_ISR()`, the woken
task is not run promptly — the ADC path drains only on the next natural
scheduling event, adding latency and jitter to SPI output.

Fix: show in the corrected ISR (see #1):

```c
if (xHigherPriorityTaskWoken == pdTRUE) {
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## 9. `xSemaphoreTake` return value is ignored

Failure mode: if the take fails (e.g. handle problems), execution proceeds to
write to SPI while *not* holding the lock, so other callers of the SPI bus can
interleave — the lock is defeated.

Fix:

```c
if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdPASS) {
    /* format + SPI_Write */
    xSemaphoreGive(spiLock);
}
```

## 10. IRQ enabled before the scheduler/task are set up

Failure mode: `NVIC_EnableIRQ(ADC_IRQn)` happens before `xTaskCreate()` and
`vTaskStartScheduler()`. An early interrupt can fire while the scheduler is not
running and the waiter task may not exist yet; the API call from the ISR then
pends a context switch that cannot be serviced.

Fix: enable the IRQ after the scheduler is running (and after the task exists),
e.g.

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
vTaskStartScheduler();
```

— and enable `ADC_IRQn` in a task/idle callback after start, or simply ensure the
IRQ is enabled only once the scheduler is up.

## 11. Minor: `main` never reports creation failures, and `Priority 2` is unverified against `configMAX_PRIORITIES`

- Check `xTaskCreate()` / `xSemaphoreCreateBinary()` / `xQueueCreate()` results.
- Confirm priority 2 is a valid priority for the configured `configMAX_PRIORITIES`.

## Corrected sketch

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    BaseType_t woken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
        /* handle drop: log/count it */
    }
    sampleCount++;
    if (woken == pdTRUE) {
        portYIELD_FROM_ISR(woken);
    }
}

void ProcessTask(void *arg) {
    uint16_t v; char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdPASS) {
                uint32_t total = sampleCount;
                snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                         (unsigned)v, (unsigned long)total);
                SPI_Write(buf, strlen(buf));
                xSemaphoreGive(spiLock);
            }
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    if ((spiLock == NULL) || (adcQueue == NULL)) {
        for (;;);
    }
    NVIC_SetPriority(ADC_IRQn, 6);   /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY */

    xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    NVIC_EnableIRQ(ADC_IRQn);
    vTaskStartScheduler();
    for (;;);
}
```
