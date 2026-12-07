# Bug list

## 1. `xQueueSend(..., portMAX_DELAY)` called from ISR

**Failure mode:** `xQueueSend()` is the task-version API. It is allowed to block and, on success with a waiting task, to request a context switch. Doing that inside an interrupt handler either corrupts the kernel's state (a task other than the "current" one gets made ready/blocked while the interrupted task's context is on the interrupt stack) or trips `configASSERT` (FreeRTOS explicitly asserts that task APIs are not called from an ISR when `configASSERT()` is enabled). Blocking forever with `portMAX_DELAY` in an ISR is meaningless anyway — an ISR cannot block.

**Fix:** use the `FromISR` variant, request a yield, and never block; count a dropped sample if the queue is full.

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdPASS) {
        droppedCount++;   /* queue full: drop this sample instead of blocking */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## 2. `NVIC_SetPriority(ADC_IRQn, 0)` — ISR priority above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Failure mode:** on Cortex-M a *numerically lower* priority value means *higher* urgency. Priority 0 is above `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5), so FreeRTOS's BASEPRI-based critical sections do **not** mask this interrupt. The ADC ISR can therefore preempt the kernel in the middle of a critical section (e.g. while it is manipulating a queue's linked list) and corrupt the queue/list structures, which shows up later as random hard faults. With `configASSERT` enabled, `vPortValidateInterruptPriority()` (called from `portENTER_CRITICAL`/API entry points) catches this and asserts.

**Fix:** set the ADC interrupt to `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) or any *less urgent* value (5–15, passed unshifted to CMSIS). Note that the plain `configMAX_SYSCALL_INTERRUPT_PRIORITY` macro holds the *shifted* value (`5 << (8 - configPRIO_BITS)` = 0x50 for 4 priority bits), so it must not be passed to `NVIC_SetPriority`. Also make sure the priority grouping gives all bits to preemption priority, e.g. `NVIC_SetPriorityGrouping(0)` (NVBITS=4 / `NVIC_PriorityGroup_4` on STM32):

```c
NVIC_SetPriorityGrouping(0);                                   /* all bits = preempt priority */
NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); /* 5, unshifted; 5..15 legal */
```

## 3. Queue item size mismatch

**Failure mode:** the queue is created with `sizeof(uint32_t)` item size but the code sends/receives a `uint16_t`. `xQueueSend` copies 4 bytes starting at the 2-byte `val`, over-reading the ISR's stack by 2 bytes. Worse, `xQueueReceive` copies 4 bytes into the 2-byte `v` in `ProcessTask`, overwriting adjacent stack memory (`buf`, saved registers, etc.) and silently corrupting memory.

**Fix:** create the queue with the correct item size — ideally using `sizeof` of the actual variable so the two can never drift apart:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));   /* or sizeof(val) consistently */
```

## 4. `xSemaphoreCreateBinary()` used as a mutex

**Failure mode:** a binary semaphore is created in the **EMPTY** state, so the first `xSemaphoreTake(spiLock, portMAX_DELAY)` blocks forever. Nothing is ever written to SPI, and since `ProcessTask` never receives another item, the queue fills up and all subsequent samples are dropped. In addition, a binary semaphore has no priority inheritance, so a high-priority task waiting on the SPI resource can be indefinitely priority-inverted by a low-priority task that holds it — the wrong primitive for mutual exclusion.

**Fix:** create a mutex:

```c
spiLock = xSemaphoreCreateMutex();
```

## 5. Task stack too small (64 words)

**Failure mode:** `xTaskCreate(..., 64, ...)` specifies 64 **words** = 256 bytes on Cortex-M4. The 64-byte `buf`, newlib's `sprintf` (which typically consumes hundreds of bytes to over 1 KB of stack) and the exception context frame (plus the extra FPU lazy-stacking frame if FP is enabled) together overflow the stack, silently corrupting the TCB, the task that owns this stack region, or adjacent memory.

**Fix:** give the task a realistic stack (e.g. 512 words), enable stack-overflow checking, implement the overflow hook, use `snprintf` to bound the output, and provide reentrancy support for newlib's printf family (or use a lightweight printf):

```c
xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);   /* words; size with uxTaskGetStackHighWaterMark() */

/* FreeRTOSConfig.h: */
#define configCHECK_FOR_STACK_OVERFLOW  2

void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) {
    (void)xTask; (void)pcTaskName;
    for (;;) { /* halt / log / reset */ }
}

/* snprintf instead of sprintf: */
snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", (unsigned)v, sampleCount);
```

Newlib's `printf` family uses per-task reentrancy state: set `configUSE_NEWLIB_REENTRANT` to 1 (and provide the `_sbrk` / malloc-lock syscall stubs), or avoid it entirely with a lightweight `int`-only formatter.

## 6. `sampleCount` not `volatile`, incremented unconditionally, read unsynchronized

**Failure mode:** `sampleCount` is shared between the ISR and the task but is not `volatile`, so the compiler may cache it in a register or hoist the read out of the loop, and the task may never see updates. It is also incremented even when the send failed (miscounting accepted samples).

**Fix:** declare it `volatile` and increment only on a successful send (keep a separate dropped counter). A 32-bit aligned load/store is atomic on Cortex-M4, so `volatile` alone is sufficient here. (If the counter ever became 64-bit, or if the task performed a read-modify-write on it, wrap the access in a critical section.)

```c
static volatile uint32_t sampleCount;
static volatile uint32_t droppedCount;

void ADC_IRQHandler(void) {
    ...
    if (xQueueSendFromISR(...) == pdPASS) sampleCount++;
    else                                 droppedCount++;
    ...
}
```

## 7. Format specifier portability

**Failure mode:** `%lu` expects `unsigned long`, but `sampleCount` is `uint32_t`, which is `unsigned long` only on some ABIs (the typedef is toolchain-dependent: `unsigned long` with arm-none-eabi-gcc's newlib, but `unsigned int` on other toolchains/libcs) — this is undefined behavior / prints the wrong width. `%u` with `uint16_t` happens to be fine because of default integer promotion.

**Fix:** use the `PRIu32` macro from `<inttypes.h>`, or cast explicitly; also cast `v` to `unsigned`:

```c
#include <inttypes.h>
snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", (unsigned)v, sampleCount);
/* alternative: */ snprintf(buf, sizeof buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)sampleCount);
```

## 8. Return values never checked; IRQ enabled before objects exist

**Failure mode:** `xQueueCreate`, `xSemaphoreCreate*` and `xTaskCreate` can all fail (heap exhausted → `NULL` handle). The code then either dereferences a NULL handle inside the ISR/task or silently never runs `ProcessTask` at all. If `vTaskStartScheduler()` *returns*, it means the idle or timer task could not be created, and the `for(;;)` loop then spins with the system in an undefined state. Separately, `NVIC_EnableIRQ(ADC_IRQn)` is called before the scheduler starts and before the queue/mutex creation has been checked for NULL: if creation failed, the ISR uses a NULL handle. Also, an ISR that requests a yield before the scheduler is running is unsafe.

**Fix:** check every handle with `configASSERT` (or an error handler), enable the ADC interrupt only after all objects are created and the creation checks passed — ideally at the start of `ProcessTask` — and treat a return from `vTaskStartScheduler` as fatal:

```c
spiLock  = xSemaphoreCreateMutex();
adcQueue = xQueueCreate(16, sizeof(uint16_t));
configASSERT(spiLock != NULL);
configASSERT(adcQueue != NULL);

NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); /* 5, unshifted; 5..15 legal */
BaseType_t ok = xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL);
configASSERT(ok == pdPASS);

/* enable the interrupt only now, after objects exist (best: inside ProcessTask) */
NVIC_EnableIRQ(ADC_IRQn);

vTaskStartScheduler();
configASSERT(0); /* scheduler only returns if idle/timer task creation failed */
for (;;) {}
```

---

# Corrected code

```c
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"

#include <stdio.h>
#include <string.h>
#include <inttypes.h>

static QueueHandle_t     adcQueue;
static SemaphoreHandle_t spiLock;

static volatile uint32_t sampleCount;   /* accepted samples (volatile: shared with ISR) */
static volatile uint32_t droppedCount;  /* samples dropped because the queue was full   */

#define ADC_TASK_STACK_WORDS 512        /* tune with uxTaskGetStackHighWaterMark() */

void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;

    /* FromISR API: never blocks, never blocks the caller on a full queue */
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) == pdPASS) {
        sampleCount++;
    } else {
        droppedCount++;                 /* errQUEUE_FULL: drop, don't block */
    }

    /* 32-bit aligned access; atomic on Cortex-M4, so no critical section needed */
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];

    /* Enable the ADC interrupt only now: queue, mutex and this task all exist */
    NVIC_EnableIRQ(ADC_IRQn);

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(spiLock, portMAX_DELAY);      /* mutex: with priority inheritance */
            snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", (unsigned)v, sampleCount);
            SPI_Write(buf, strlen(buf));
            xSemaphoreGive(spiLock);
        }
    }
}

int main(void) {
    /* All priority bits are preemption bits (NVBITS=4 on STM32: NVIC_PriorityGroup_4) */
    NVIC_SetPriorityGrouping(0);

    spiLock  = xSemaphoreCreateMutex();                 /* not a binary semaphore */
    adcQueue = xQueueCreate(16, sizeof(uint16_t));     /* item size matches uint16_t */

    configASSERT(spiLock  != NULL);                    /* creation can fail on a small heap */
    configASSERT(adcQueue != NULL);

    /* Numerically lower = more urgent: must NOT be above configMAX_SYSCALL_INTERRUPT_PRIORITY,
       otherwise BASEPRI critical sections don't mask this ISR. CMSIS takes the unshifted value. */
    NVIC_SetPriority(ADC_IRQn, configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY); /* 5, unshifted; 5..15 legal */

    BaseType_t ok = xTaskCreate(ProcessTask, "proc", ADC_TASK_STACK_WORDS, NULL, 2, NULL);
    configASSERT(ok == pdPASS);

    /* IRQ is enabled at the start of ProcessTask, i.e. after all objects exist. */

    vTaskStartScheduler();

    /* Only reached if the idle/timer task could not be created: fatal. */
    configASSERT(0);
    for (;;) { }
}

/* Stack overflow hook (with configCHECK_FOR_STACK_OVERFLOW 2 in FreeRTOSConfig.h) */
void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) {
    (void)xTask;
    (void)pcTaskName;
    for (;;) { /* log / reset */ }
}

/* If newlib printf is used, FreeRTOSConfig.h must set: #define configUSE_NEWLIB_REENTRANT 1
   (plus newlib syscall stubs / heap), or use a lightweight printf instead. */
```