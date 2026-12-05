# FreeRTOS Bug Review (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — FreeRTOS "FromISR" API used from an interrupt with a blocking timeout

**Code:**
```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** `xQueueSend()` is the task-level API. Calling it from an ISR is illegal in FreeRTOS: it can block. `portMAX_DELAY` from an ISR context hangs/corrupts the kernel (an ISR must never block). It also never triggers the yield logic needed to wake a higher-priority task waiting on the queue.

**Fix:** Use the interrupt-safe API with a zero timeout and request a context switch if one is needed:
```c
void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    BaseType_t ok = xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    (void)ok; /* optionally count drops if queue is full */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Bug 2 — ISR priority below the syscall threshold (wrong "safety" direction)

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);   /* 0 = highest priority */
NVIC_EnableIRQ(ADC_IRQn);
```

**Failure mode:** On Cortex-M, a *numerically lower* NVIC value means *higher* electrical priority. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means interrupts with priority value **0–4 outrank the kernel's critical section** and are therefore **not allowed to call any FreeRTOS API** (`xQueueSend*`, `portYIELD_FROM_ISR`, etc.). With priority 0, the ISR can preempt `taskENTER_CRITICAL()` regions and corrupt kernel data structures (queue linked lists, ready lists) nondeterministically.

**Fix:** Set the ADC interrupt priority to 5 or numerically higher (lower urgency), e.g.:
```c
NVIC_SetPriority(ADC_IRQn, 5);  /* must be >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
```
(Also ensure ` NVIC_PRIORITY_GROUPS`/subpriority handling matches `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` config.)

## Bug 3 — Queue item size mismatch (4-byte queue, 2-byte sender/receiver)

**Code:**
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* items are 4 bytes */
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);   /* copies 4 bytes from a 2-byte object */
```

**Failure mode:** The queue copies `uxItemSize` (4) bytes from `&val`. Since `val` is only 2 bytes, this reads 2 bytes past the local variable (garbage in the upper half-word), and the receiver similarly writes 4 bytes into a 2-byte variable — a stack corruption / undefined behavior on both sides.

**Fix:** Make the sizes agree:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
/* or store a uint32_t in the ISR and receive into uint32_t */
```

## Bug 4 — `sampleCount` shared between ISR and task without protection (and not `volatile`)

**Code:**
```c
static uint32_t sampleCount;   /* no volatile */
...
sampleCount++;                 /* ISR: non-atomic read-modify-write */
sprintf(buf, "... total=%lu\r\n", v, sampleCount);  /* task reads it */
```

**Failure mode:** `sampleCount++` is a load-modify-store. If the task or another interrupt context touches it, updates can be lost. More subtly, without `volatile` the compiler may cache the value in the task loop and never observe ISR updates. Even on Cortex-M4 (atomic word loads/stores), `++` itself is not atomic.

**Fix:** Mark it `volatile` and guard the increment, or update it under a critical section in the ISR:
```c
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    ...
    taskENTER_CRITICAL_FROM_ISR();
    sampleCount++;
    taskEXIT_CRITICAL_FROM_ISR(...);
    ...
}
```
(Reading a single aligned 32-bit word in the task is atomic on Cortex-M4, so the task-side read needs no lock.)

## Bug 5 — Binary semaphore never given before first take (deadlock)

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);   /* blocks forever — semaphore starts empty */
```

**Failure mode:** A binary semaphore created with `xSemaphoreCreateBinary()` starts in the **empty (not-available)** state. The first `xSemaphoreTake()` in `ProcessTask` blocks forever; nothing ever gives it. The task (and thus all SPI output) deadlocks immediately.

**Fix:** Either give it once after creation, or (better) use a mutex, which starts "available":
```c
spiLock = xSemaphoreCreateMutex();
```

## Bug 6 — Mutex needed for priority inversion: binary semaphore has no priority inheritance

**Code:** `spiLock = xSemaphoreCreateBinary();` used as a mutual-exclusion lock.

**Failure mode:** Even after fixing Bug 5, a binary/counting semaphore provides no priority inheritance. If a low-priority task holds the SPI lock and a high-priority task blocks on it while medium-priority tasks run, you get unbounded priority inversion.

**Fix:** Use `xSemaphoreCreateMutex()` (includes priority inheritance and correct "already-held" semantics for tasks).

## Bug 7 — Insufficient task stack for `ProcessTask` (stack overflow)

**Code:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
...
uint16_t v; char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** The stack depth is 64 **words** (256 bytes on Cortex-M4). `ProcessTask` alone needs the 64-byte buffer plus `sprintf` frame — `sprintf` (especially newlib's, with `%lu` formatting) routinely uses a few hundred bytes to >1 KB — plus the exception frame and the task control context. This overflows the stack, corrupting adjacent memory (often the next task's stack or the TCB).

**Fix:** Give a realistically sized stack, e.g. `xTaskCreate(ProcessTask, "proc", 256, ...)` (256 words = 1 KB), and enable `configCHECK_FOR_STACK_OVERFLOW`. Better: replace `sprintf` with `snprintf(buf, sizeof(buf), ...)` and/or avoid `%lu` by using a lighter formatter.

## Bug 8 — Unbounded `sprintf` / unchecked output length

**Code:**
```c
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
SPI_Write(buf, strlen(buf));
```

**Failure mode:** `sprintf` has no bounds; a large `sampleCount` plus format text could exceed 64 bytes and overflow `buf` (secondary to Bug 7, but an independent defect).

**Fix:**
```c
int n = snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)sampleCount);
if (n > 0) SPI_Write(buf, n);
```

## Bug 9 — Queue overflow behavior in the ISR is unhandled

**Code:**
```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   /* after fix: FromISR with 0 timeout */
```

**Failure mode:** If `ProcessTask` falls behind, the 16-deep queue fills. Whatever the ISR does then must be defined: blocking is illegal (see Bug 1); silently ignoring drops samples with no indication.

**Fix:** With `xQueueSendFromISR(..., 0)` check the return value and, e.g., increment a dropped-sample counter or set an error flag, so data loss is observable.

## (Minor) `main()` and scheduler notes

- `vTaskStartScheduler()` normally never returns; the `for(;;);` fallback is fine but should ideally signal an error (e.g., idle-task creation failure due to heap exhaustion — note `xQueueCreate`/`xSemaphoreCreate*` return values are unchecked, so if `pvPortMalloc` fails, `ProcessTask` receives a `NULL` handle and misbehaves).
- Check creation results:
```c
configASSERT(adcQueue != NULL);
configASSERT(spiLock != NULL);
configASSERT(xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) == pdPASS);
```

## Corrected sketch

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    taskENTER_CRITICAL_FROM_ISR();
    sampleCount++;
    taskEXIT_CRITICAL_FROM_ISR(xHigherPriorityTaskWoken);

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
        droppedCount++;
    }
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint32_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            int n = snprintf(buf, sizeof(buf), "ADC=%lu total=%lu\r\n",
                             (unsigned long)v, (unsigned long)sampleCount);
            if (n > 0) SPI_Write(buf, n);
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateMutex();          /* available state + inheritance */
    adcQueue = xQueueCreate(16, sizeof(uint16_t)); /* match uint16_t payload */
    configASSERT(spiLock && adcQueue);

    NVIC_SetPriority(ADC_IRQn, 5);              /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;); /* scheduler could not start (heap exhaustion) */
}
```