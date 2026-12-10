# Bugs in FreeRTOS ADC/SPI code

Assumed platform: Cortex-M4 with `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` (interrupts with numeric priority ≤ 5 are syscall-safe; critical sections mask numerically ≥ 5), configPRIO_BITS = 4, 32-bit words.

---

## 1. Blocking API used inside an ISR (`xQueueSend` from the interrupt)

**Failure mode**
`xQueueSend(adcQueue, &val, portMAX_DELAY)` is a task API that **blocks**. Calling it from an ISR is illegal:

- If the queue is full (16 items already waiting), the "blocking" ISR never returns. The interrupt never exits, so the system hangs (no more tasks run, no more interrupts, tick effectively frozen).
- Even when the queue has space, the task-blocking path (`vTaskSuspend`/queue-wait logic) is not legal from an interrupt and is only safe via the `FromISR` variants.

**Fix**
Use the interrupt-safe variant and a non-blocking timeout, and resume the woken task:

```c
void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    sampleCount++;
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Handle the return of `xQueueSendFromISR` (e.g., `pdFAIL` when the queue is full) by dropping the sample (or counting dropped samples) — do **not** block.

---

## 2. Queue item size does not match the data type (`uint32_t` vs `uint16_t`)

**Failure mode**
```c
static QueueHandle_t adcQueue;   // created with sizeof(uint32_t)
```
but the item sent is a `uint16_t` (2 bytes).

- **Send side:** `xQueueSend` copies `sizeof(uint32_t)` = 4 bytes from `&val`. `val` is only 2 bytes on the stack, so the ISR reads 2 bytes of adjacent, undefined stack — garbage is stored in the queue.
- **Receive side:** `xQueueReceive(adcQueue, &v, ...)` copies 4 bytes into `v`, which is a 2-byte stack variable — this **overwrites adjacent locals / stack memory**, causing stack corruption/crashes or silent garbage readings.

**Fix — make the two consistent.** Either use a 2-byte item:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

…or store a `uint32_t` everywhere (`uint32_t val = ADC1->DR; uint32_t v;`):

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // and uint32_t val/v
```

Do one or the other; never mix them.

---

## 3. Task stack size far too small

**Failure mode**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```
`64` is **words**, so the stack is 64 × 4 = 256 bytes. `ProcessTask` calls `sprintf` (which needs several hundred bytes), `SPI_Write`, and holds `buf[64]` on the stack. The task will overflow its stack → stack corruption, crashes or mysterious hangs.

**Fix** — give it a realistic depth (e.g. 512–1024 words on a Cortex-M):

```c
#define PROCESS_TASK_STACK_WORDS 512
xTaskCreate(ProcessTask, "proc", PROCESS_TASK_STACK_WORDS, NULL, 2, NULL);
```

---

## 4. `sampleCount` is shared between the ISR and the task without synchronization / `volatile`

**Failure mode**
`sampleCount` is modified in `ADC_IRQHandler()` (ISR) and read in `ProcessTask()`. Without `volatile`, the compiler may cache/hoist the read, so the task can print a stale or frozen total across loop iterations (the value read by `sprintf` is not guaranteed to be current). Reading a `uint32_t` is atomic on Cortex-M4 (aligned 32-bit access), so there is no tearing, but the read is still unordered with respect to the ISR and the compiler.

**Fix** — declare it `volatile` and take a consistent snapshot under `taskENTER_CRITICAL()`/critical section for the printf (or read it once atomically under a critical section):

```c
static volatile uint32_t sampleCount;
```

```c
/* inside the task */
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", (unsigned int)v, (unsigned long)total);
```

---

## 5. `sprintf` (unsafe) and type/format mismatch

**Failure mode**
```c
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

- `v` is `uint16_t`, promoted to `int` (signed), but `%u` expects `unsigned int` — a technically mismatched conversion; with values up to 65535 it is usually benign, but it is UB.
- `sprintf` is unbounded: it writes `buf[64]` with no length check. Format is short today, but it is fragile and non-portable — `snprintf` is the safe alternative.

**Fix**
```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
         (unsigned int)v, (unsigned long)sampleCount);
```

(`%lu` and `uint32_t` match on 32-bit ARM; if `configPRIO_BITS`/ABI differ, use `%u` + `(unsigned int)`.)

---

## 6. ADC interrupt priority 0 — legal but inappropriate / unnecessary

**Failure mode / consideration**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```
Priority 0 is the highest and numerically ≤ `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5), so calling FromISR APIs from this ISR is **legal**. However, it means the ADC ISR can preempt everything — including the SysTick interrupt (tick is set to priority 6 = configMAX_SYSCALL_INTERRUPT_PRIORITY+1), higher-priority task/kernel interrupts, and the scheduler-critical windows — and any slow ADC handler would starve lower-priority interrupts and increase latency for everything else.

**Fix**
Pick a priority that is still ≤ 5 but not needlessly 0 (e.g. 5, or your application's worst-case interrupt priority); keep the ISR short.

```c
NVIC_SetPriority(ADC_IRQn, 5);
```

---

## 7. Missing `portYIELD_FROM_ISR` / woken-task handling

**Failure mode**
Even after fixing the ISR to `xQueueSendFromISR`, without `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` the woken `ProcessTask` is only scheduled at the next tick — it does not run immediately when data arrives, adding latency and the possibility of the queue filling before the task is serviced.

**Fix** (shown in Bug 1): capture `xHigherPriorityTaskWoken` and call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end of the handler.

---

## Summary of the corrected code

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include <stdio.h>
#include <string.h>

static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) == pdFAIL) {
        /* queue full: drop sample */
    }
    sampleCount++;
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];
    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);
            uint32_t total;
            taskENTER_CRITICAL();
            total = sampleCount;
            taskEXIT_CRITICAL();
            snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n",
                     (unsigned int)v, (unsigned long)total);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    spiLock  = xSemaphoreCreateBinary();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));   /* match item type */
    if (adcQueue == NULL || spiLock == NULL) { for (;;); }
    NVIC_SetPriority(ADC_IRQn, 5);                   /* syscall-safe, not max */
    NVIC_EnableIRQ(ADC_IRQn);
    xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
    vTaskStartScheduler();
    for (;;);
}
```
