# FreeRTOS code review: bugs, failure modes and fixes

Target: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`. The bugs are listed from most to least severe.

---

## 1. A blocking, non-ISR queue API is called from an interrupt

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // inside ADC_IRQHandler
```

**What goes wrong:** `xQueueSend` is a task-level API. It enters a critical section with `taskENTER_CRITICAL`, which is not ISR-safe and corrupts `uxCriticalNesting`. When the queue is full it tries to *block* the "current task" for `portMAX_DELAY`. An ISR cannot block. FreeRTOS would put whichever task was interrupted onto the queue's waiting list and request a context switch from inside the handler. That corrupts the kernel lists, causes a deadlock or HardFault, or triggers `configASSERT` (`portASSERT_IF_IN_ISR` / `vPortValidateInterruptPriority`). The code also never asks for a context switch, so even when it "works", `ProcessTask` only runs at the next tick and latency suffers.

**Fix:** Use `xQueueSendFromISR`, which never blocks, and then call `portYIELD_FROM_ISR`.

```c
BaseType_t woken = pdFALSE;
if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
    /* queue full: sample dropped - count it, set a flag, etc. */
}
portYIELD_FROM_ISR(woken);
```

## 2. The ADC interrupt priority (0) is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**What goes wrong:** On Cortex-M, a numerically lower value means a higher priority. FreeRTOS uses BASEPRI to mask only the interrupts at priority 5 and below (numerically ≥ 5). An ISR at priority 0 is never masked, so it can run in the middle of a kernel critical section and change queue or list structures while the kernel is updating them. The result is random, hard-to-reproduce corruption and HardFaults. With `configASSERT` defined, `vPortValidateInterruptPriority()` asserts on the first `...FromISR` call.

**Fix:** Any ISR that calls FreeRTOS APIs must have a priority numerically **≥ 5**. Note that `NVIC_SetPriority` takes the *unshifted* value. Also put all priority bits into preemption priority (no sub-priority), because the port asserts on this too:

```c
NVIC_SetPriorityGrouping(0);           /* STM32: NVIC_PRIORITYGROUP_4 */
NVIC_SetPriority(ADC_IRQn, 6);         /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY (5) */
```

## 3. The queue item size does not match the data type (`uint32_t` vs `uint16_t`)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));
uint16_t val; ...   uint16_t v; ...
```

**What goes wrong:** The queue copies **4 bytes** each time.
- **Send:** it reads 2 bytes past `val` on the ISR stack (stack over-read), so it sends garbage in the upper half.
- **Receive:** `xQueueReceive` writes 4 bytes into the 2-byte `v`. That overwrites whatever is next to it on `ProcessTask`'s stack (for example part of `buf`, saved registers or the return address). This is silent stack corruption.

**Fix:** Make the item size match the type, and check that creation succeeded:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
configASSERT(adcQueue != NULL);
```

## 4. A binary semaphore is used as a lock and starts out empty, so the task deadlocks

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);
```

**What goes wrong:** `xSemaphoreCreateBinary()` creates the semaphore in the **empty** state. The first `xSemaphoreTake(..., portMAX_DELAY)` blocks forever, so `ProcessTask` never writes anything. After that the queue fills and every later sample is dropped (or the system crashes, because of bug 1). Even if it were given once at startup, a binary semaphore is the wrong primitive for mutual exclusion. It has no priority inheritance, so priority inversion becomes possible once other tasks share the SPI bus, and it has no ownership checking.

**Fix:** Use a mutex. It is created "available" and supports priority inheritance. Check the return value of the take as well:

```c
spiLock = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);
...
if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
    ...
    xSemaphoreGive(spiLock);
}
```

## 5. The task stack is far too small: stack overflow

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**What goes wrong:** The stack depth is given in **words**, so 64 words is 256 bytes. The task frame already uses about 64 bytes on `buf[64]`. It also needs the context-save area (about 17 words, plus 16+ more if the FPU is used on the M4F), and then `sprintf` runs on top of that. newlib's `sprintf`/`vfprintf` typically needs **hundreds of bytes to over 1 KB** of stack. The stack overflows into the TCB or the neighbouring heap blocks, and the system crashes unpredictably.

**Fix:** Give the task a realistic stack, enable overflow detection, and measure the real usage:

```c
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);   /* 2 KB; tune with uxTaskGetStackHighWaterMark() */
/* FreeRTOSConfig.h */
#define configCHECK_FOR_STACK_OVERFLOW 2
```

Also check the result of `xTaskCreate` (`pdPASS`). Prefer `snprintf`, or a lightweight printf, to reduce stack use. If newlib is used from several tasks, set `configUSE_NEWLIB_REENTRANT 1` (or use a thread-safe printf).

## 6. `sprintf` into a fixed buffer has no bounds check

**What goes wrong:** Today the worst case is `"ADC=65535 total=4294967295\r\n"`, which is 29 bytes. That fits, but nothing enforces it. If the format string is edited later, a buffer overflow follows.

**Fix:**

```c
int n = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", (unsigned)v, count);
if (n > 0) SPI_Write(buf, (n < (int)sizeof buf) ? (size_t)n : sizeof buf - 1);
```

## 7. `sampleCount` is shared between the ISR and the task without `volatile` or a consistent snapshot

```c
static uint32_t sampleCount;    // written in ISR, read in task
```

**What goes wrong:**
- It is not `volatile`. The compiler may keep it in a register or hoist the read, so the task can print stale values (especially with LTO or inlining of `ProcessTask`'s loop).
- It is incremented even when the send fails (once bug 1 is fixed, the send fails whenever the queue is full). That makes it a count of interrupts, not of samples queued, and nothing reports the dropped samples.
- The printed `total` has no fixed relation to `v`. Other samples may have arrived since `v` was queued.

A 32-bit aligned read on the M4 is atomic, and only the ISR writes the variable, so there is no torn read. The visibility problem and the semantic problems are still real.

**Fix:** Declare it `volatile`. Count successful sends and dropped samples separately. Take one snapshot of the counter in the task:

```c
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;
```

## 8. The `%lu` format specifier does not portably match `uint32_t`

**What goes wrong:** `uint32_t` is `unsigned long` on arm-none-eabi GCC but `unsigned int` on some other toolchains/ABIs. If they differ, the behaviour is undefined (wrong output or a misaligned varargs read). `%u` for a `uint16_t` is fine after promotion, but an explicit cast is clearer.

**Fix:** Use `PRIu32` from `<inttypes.h>`, or cast to `(unsigned long)`.

## 9. The interrupt is enabled before the scheduler starts, and nothing is checked for failure

**What goes wrong:**
- `NVIC_EnableIRQ` runs before the task and the scheduler exist. With priority 0 (bug 2) the ISR can fire immediately and call into the kernel before it is running. Even with a correct priority, the ADC IRQ can fire as soon as BASEPRI is cleared and fill the queue before the consumer runs. In the safest pattern, the ADC IRQ is enabled only after every object it uses is created, ideally from the task once the scheduler is running.
- The return values of `xSemaphoreCreate*`, `xQueueCreate` and `xTaskCreate` are ignored. If the heap is too small, the code goes on to use NULL handles. If `vTaskStartScheduler()` returns because there was no heap for the idle or timer task, the `for(;;)` at the end hides the failure without any message.

**Fix:** Check every result with `configASSERT`, and enable the IRQ last (or from inside the task).

---

## Corrected code

```c
#include <stdio.h>
#include <string.h>
#include <inttypes.h>
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

void ADC_IRQHandler(void)
{
    BaseType_t woken = pdFALSE;
    uint16_t val = (uint16_t)ADC1->DR;          /* reading DR clears EOC */

    if (xQueueSendFromISR(adcQueue, &val, &woken) == pdPASS) {
        sampleCount++;
    } else {
        droppedCount++;                         /* queue full: never block in an ISR */
    }
    portYIELD_FROM_ISR(woken);
}

void ProcessTask(void *arg)
{
    (void)arg;
    uint16_t v;
    char buf[64];

    /* Enable the ADC interrupt only once the consumer is running. */
    NVIC_EnableIRQ(ADC_IRQn);

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            uint32_t total = sampleCount;       /* single snapshot */
            int n = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n",
                             (unsigned)v, total);
            if (n < 0) continue;
            if (n >= (int)sizeof buf) n = (int)sizeof buf - 1;

            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
                SPI_Write(buf, (size_t)n);
                xSemaphoreGive(spiLock);
            }
        }
    }
}

int main(void)
{
    spiLock  = xSemaphoreCreateMutex();                 /* available, priority inheritance */
    adcQueue = xQueueCreate(16, sizeof(uint16_t));      /* matches element type */
    configASSERT(spiLock  != NULL);
    configASSERT(adcQueue != NULL);

    NVIC_SetPriorityGrouping(0);                        /* all bits = preemption priority */
    NVIC_SetPriority(ADC_IRQn, 6);                      /* >= configMAX_SYSCALL_INTERRUPT_PRIORITY */

    BaseType_t ok = xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
    configASSERT(ok == pdPASS);

    vTaskStartScheduler();

    /* Only reached if there was not enough heap for the idle/timer task. */
    configASSERT(0);
    for (;;);
}
```

Recommended `FreeRTOSConfig.h` settings for development: `configASSERT` defined, `configCHECK_FOR_STACK_OVERFLOW 2`, `configUSE_MALLOC_FAILED_HOOK 1`, and `configUSE_NEWLIB_REENTRANT 1` if newlib's stdio is used from more than one task.
