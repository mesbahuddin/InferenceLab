# Bugs in the FreeRTOS ADC/SPI example (Cortex-M4, configMAX_SYSCALL_INTERRUPT_PRIORITY = 5)

## 1. Blocking `xQueueSend()` called from an ISR — illegal in interrupt context

**Code**

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode**

`xQueueSend()` is a task-level API: it can block, and internally it manipulates the scheduler state (`vTaskSuspendAll()`/`xTaskPrioritySet()`/etc.). Calling it from an interrupt handler is undefined behavior — typically a config-assert, corrupted scheduler state, or a hang. `portMAX_DELAY` is doubly wrong there: an ISR can never block, and an infinite timeout would keep the exception handler spinning forever.

**Fix**

Use the interrupt-safe FromISR variant, which never blocks and returns whether a task was woken:

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
```

## 2. ADC ISR priority 0 is forbidden by `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`

**Code**

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode**

With `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, an interrupt whose *numerical* priority is `<= 5` may not call **any** FreeRTOS API function (task or `FromISR` variants). Priority 0 is the highest priority — the ISR would preempt scheduler critical sections while calling kernel APIs, which is exactly what that constant exists to prevent. (Note that priorities numerically *greater* than 5 are the ones allowed to call kernel APIs.)

**Fix**

```c
NVIC_SetPriority(ADC_IRQn, (uint8_t)(configMAX_SYSCALL_INTERRUPT_PRIORITY + 1));  /* e.g. 6 */
```

On a Cortex-M4 with 4-bit priority this leaves 6–15 available; pick e.g. 6 or higher as appropriate for your system.

## 3. Queue item size mismatch — 4-byte items for 2-byte payloads (stack/heap corruption)

**Code**

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4 bytes per item */
```

but the element is always `uint16_t` (2 bytes):

```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, portMAX_DELAY);
/* ... */
uint16_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY);
```

**Failure mode**

FreeRTOS copies `item_size` bytes in both directions:
- Send: `xQueueSend()` copies `sizeof(uint32_t)` (4) bytes out of the 2-byte local `val` → 2 bytes read past the stack variable.
- Receive: `xQueueReceive()` copies 4 bytes into the 2-byte local `v` → 2 bytes written past the local, stomping adjacent stack locals (e.g. part of `buf` or saved registers) — stack corruption.

**Fix**

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

## 4. No `portYIELD_FROM_ISR()` after waking the task

**Failure mode**

After the corrected `xQueueSendFromISR()` wakes `ProcessTask` (priority 2), if the woken task has a higher priority than the currently-running task, the context switch is *not* requested unless `portYIELD_FROM_ISR()` is called. On Cortex-M (PendSV-based yielding) the task may not start immediately, adding latency or delaying SPI output until some other yield point — or, in a fully-blocked system, appearing to hang.

**Fix**

```c
BaseType_t xHigherPriorityTaskWoken = pdFALSE;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
```

## 5. `sampleCount` race / inconsistent ordering

**Failure mode**

`sampleCount` is written in the ISR and read in `ProcessTask` with no synchronization and no volatile:
- In the corrected code the ISR runs at priority >= 6 and can preempt `ProcessTask`, so the read/write are racy (aligned 32-bit accesses on Cortex-M4 won't tear, but the value can be stale relative to the sample just received).
- Ordering: the ISR sends the item and only then increments `sampleCount`. `ProcessTask` can wake and print `total` **before** the increment, so the printed total can lag by one.
- Compilers are allowed to cache a plain `static uint32_t` in a register, ignoring the ISR's updates.

**Fix**

Make the counter volatile, increment it **before** publishing the item, and/or carry the total in the queue payload:

```c
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    uint16_t val = (uint16_t)ADC1->DR;
    sampleCount++;                    /* count first ... */
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Or make the queue carry the whole record instead of relying on global state:

```c
typedef struct { uint16_t val; uint32_t total; } AdcSample_t;
```

## 6. `ProcessTask` stack size = 64 bytes — far too small

**Code**

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode**

The task calls `xQueueReceive()`, `xSemaphoreTake()`, `sprintf()`/`strlen()` and `SPI_Write()`. `sprintf()` alone typically needs more than 64 bytes of headroom (buffer, varargs, linked-list/optimization stack usage). A 64-byte stack overflows immediately/soon, corrupting neighboring tasks/heap and causing unpredictable crashes.

**Fix**

```c
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);   /* 256–512+ recommended */
```

## 7. Format-specifier / type mismatches and `sprintf` (unbounded)

**Code**

```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode**

- `v` is `uint16_t`, promoted to `int`; `%u` expects `unsigned int` — a mismatch (benign in practice on Cortex-M, but wrong per the standard).
- `sampleCount` is `uint32_t`; `%lu` expects `unsigned long` (same size on Cortex-M, but not guaranteed to be the same type).
- `sprintf` is unbounded; a future change to the format/data could overflow `buf[64]`. The comment-size math happens to fit today (~28 bytes), but it is not enforced.

**Fix**

```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
         (unsigned int)v, (unsigned long)sampleCount);
```

(or `%u`/`%lu` with explicit casts, `PRIu16`, etc.)

## 8. Resource/handle failures unchecked and queue overflow silent

**Failure mode**

- `spiLock`, `adcQueue`, and the task are never NULL-checked; `xQueueCreate()` or `xTaskCreate()` failing would leave the code running with invalid state and then crash inside the scheduler.
- `xQueueSendFromISR()` return value is ignored: when the queue is full (16 samples buffered), samples are silently dropped with no accounting. That is a design decision — silent loss with no counter is a real failure mode to avoid.

**Fix**

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint16_t));
if (spiLock == NULL || adcQueue == NULL) { /* fatal error */ }

BaseType_t xHigherPriorityTaskWoken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
    /* queue full: count drops / log / leave it for the caller */
}
portYIELD_FROM_ISR(xHigherPriorityTaskWoken);

if (xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) != pdPASS) { /* fatal */ }
```

## 9. (Assumption / note) The ISR never clears or acknowledges the ADC interrupt

The handler reads `ADC1->DR` but never clears the DMA/interrupt flag. Whether this is a real bug depends on the board/peripheral; check the ADC driver (e.g. `ADC1->SR &= ~ADC_SR_EOC;` / clear `ADC_IER`) so a spurious re-fire cannot loop the ISR indefinitely. This is peripheral-specific and cannot be verified from the snippet, but it is the most common follow-on crash after the FreeRTOS fixes above are applied.

## Corrected sketch

```c
static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void)
{
    uint16_t val = (uint16_t)ADC1->DR;   /* also clear the ADC interrupt flag */
    sampleCount++;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg)
{
    uint16_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                     (unsigned int)v, (unsigned long)sampleCount);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void)
{
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));
    if (spiLock == NULL || adcQueue == NULL) { for (;;); }

    NVIC_SetPriority(ADC_IRQn, (uint8_t)(configMAX_SYSCALL_INTERRUPT_PRIORITY + 1));
    NVIC_EnableIRQ(ADC_IRQn);

    if (xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) != pdPASS) { for (;;); }

    vTaskStartScheduler();
    for (;;);
}
```
