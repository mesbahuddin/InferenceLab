# FreeRTOS Bug Analysis

Target: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`.

## 1. `xQueueSend(..., portMAX_DELAY)` called from an ISR

**Failure mode**

`ADC_IRQHandler` calls the *task-level* `xQueueSend()` from interrupt context. Two things are wrong at once:

- It uses the non-`FromISR` API inside an ISR. The plain API contains kernel critical sections built on `taskENTER_CRITICAL()`/SVC-style calls that are not valid in interrupt context. With `configASSERT` enabled, FreeRTOS asserts: in the Cortex-M4 port, `taskENTER_CRITICAL()` → `vPortEnterCritical()` contains `configASSERT((portNVIC_INT_CTRL_REG & portVECTACTIVE_MASK) == 0)`, which fires when a task-level API is called from an ISR. With asserts disabled, the kernel's internal state (ready lists, critical-section counters, the blocked-task bookkeeping) gets corrupted, which typically leads to a hard fault, a list corruption crash, or a deadlock the next time the scheduler runs.
- Even if the call "worked", `portMAX_DELAY` means "block forever if full". An ISR can never block; if the queue is full (e.g. the consumer task stalls), the CPU is deadlocked inside the interrupt handler.
- Finally, no context switch is ever requested, so if the send had woken a higher-priority task, that task would not run until the next SysTick.

**Fix**

Use the `FromISR` API, pass a `BaseType_t xHigherPriorityTaskWoken` flag, request a yield with `portYIELD_FROM_ISR()`, and handle `errQUEUE_FULL` (here by counting an overrun instead of blocking):

```c
void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) != pdTRUE) {
        overrunCount++;   /* queue full: drop the sample, never block in an ISR */
    } else {
        sampleCount++;
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## 2. `NVIC_SetPriority(ADC_IRQn, 0)` — priority above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Failure mode**

On Cortex-M the NVIC uses *descending urgency*: a **lower number means higher urgency**. Priority `0` is numerically below `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, i.e. more urgent than the kernel's interrupt mask level. FreeRTOS masks interrupts with BASEPRI up to `configMAX_SYSCALL_INTERRUPT_PRIORITY`; BASEPRI cannot mask this ADC interrupt, so it can preempt the kernel *in the middle of a critical section* (e.g. while a list is being updated in `xQueueSendFromISR`/scheduler code). That corrupts the queue structures and ready lists — random crashes or wrong scheduling later. With `configASSERT` enabled, `vPortValidateInterruptPriority()` (called from yield/isr APIs) trips the assertion the first time the ISR calls a FreeRTOS function.

**Fix**

The ISR calls FreeRTOS API functions, so its priority number must be **numerically >= 5** (any value from 5 to `configLIBRARY_LOWEST_INTERRUPT_PRIORITY` is legal):

```c
/* All API-calling interrupts: numerically >= configMAX_SYSCALL_INTERRUPT_PRIORITY */
NVIC_SetPriorityGrouping(0);            /* all implemented bits are preemption priority */
/* Unshifted value: numerically >= 5 and <= 15 (the lowest priority with 4 bits) */
NVIC_SetPriority(ADC_IRQn, 6);
```

Notes:

- `NVIC_SetPriority()` takes the unshifted priority (0–15 on a 4-bit STM32F4). The FreeRTOS port compares against the shifted value `configMAX_SYSCALL_INTERRUPT_PRIORITY` = `5 << (8 - __NVIC_PRIO_BITS)` = 0x50. So pass `5`..`15` to NVIC_SetPriority, never the shifted macro.
- `NVIC_SetPriorityGrouping(0)` guarantees all implemented priority bits are preemption-priority bits, so the number you write is the number the kernel compares against BASEPRI. Do this once at startup, before any interrupts run.

## 3. Binary semaphore used as a mutex (starts empty, no priority inheritance)

**Failure mode**

`xSemaphoreCreateBinary()` creates the semaphore **empty** (not "taken"). The first `xSemaphoreTake(spiLock, portMAX_DELAY)` therefore blocks **forever** — nobody ever gives it — so `ProcessTask` deadlocks on its very first sample. With the producer still running, the queue then fills up and every subsequent sample is lost.

Even if you "fix" that by giving the semaphore once after creation (a bad workaround that does work), a binary semaphore has **no priority inheritance**: if a high-priority task blocks on the SPI bus while a low-priority task holds the lock, any medium-priority task can preempt the holder, causing priority inversion — bounded but unpredictable SPI latency.

**Fix**

Use a mutex, which is created *available* and implements priority inheritance:

```c
spiLock = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);
```

Do **not** just do `xSemaphoreGive(spiLock)` after `xSemaphoreCreateBinary()` — that papers over the initial-state bug but still lacks priority inheritance. (Requires `configUSE_MUTEXES 1`.)

## 4. Queue item size is `sizeof(uint32_t)` but the items are `uint16_t`

**Failure mode**

The queue is created with a 4-byte item size, but both endpoints use a 2-byte `uint16_t`:

- `xQueueSend(adcQueue, &val, ...)` **reads 4 bytes** from the 2-byte stack variable `val` and enqueues 2 bytes of garbage (whatever follows `val` on the ISR stack).
- `xQueueReceive(adcQueue, &v, ...)` **writes 4 bytes** into the 2-byte `v`, overwriting adjacent stack memory in `ProcessTask` — `buf`, saved registers, or even the caller's frame. This is silent stack corruption that shows up as bizarre, unrelated failures.

**Fix**

Make the item size match the type, preferably by using `sizeof` of the variable consistently:

```c
uint16_t v;
adcQueue = xQueueCreate(16, sizeof(v));      /* 2-byte items */
/* or explicitly: xQueueCreate(16, sizeof(uint16_t)); */
```

The ISR must then also send a `uint16_t`, which it does — so `sizeof(uint16_t)` everywhere is the fix.

## 5. Task stack of 64 words is far too small

**Failure mode**

`xTaskCreate(ProcessTask, "proc", 64, ...)` — the stack depth argument is in **words, not bytes**, so this is 256 bytes on Cortex-M4. That is nowhere near enough:

- `sprintf` from newlib can easily use hundreds of bytes to over 1 KB of stack (it may pull in float/integer formatting machinery).
- The 64-byte `buf` alone eats a quarter of it.
- Add the exception context frame (~32 bytes, plus a 100+ byte extended FPU frame on Cortex-M4F if the FPU is used) and the port's bookkeeping.

The result is a **stack overflow**: FreeRTOS only detects it if `configCHECK_FOR_STACK_OVERFLOW` is enabled (and here it corrupts the TCB or neighboring memory silently, because the overflow hook is presumably not configured), leading to random corruption, corrupted lists, and crashes that are impossible to trace back to this line.

**Fix**

Give the task a realistic stack and enable detection:

```c
xTaskCreate(ProcessTask, "proc", 256 /* words = 1 KB */, NULL, 2, NULL);
/* 512 words (2 KB) if newlib printf pulls in heavy machinery */

/* In FreeRTOSConfig.h */
#define configCHECK_FOR_STACK_OVERFLOW  2   /* method 2: check the canary pattern */

void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) {
    (void)xTask; (void)pcTaskName;
    taskDISABLE_INTERRUPTS();
    for (;;) { }   /* or log and reset */
}
```

Also verify empirically with `uxTaskGetStackHighWaterMark()` after a few samples, and prefer `snprintf` or a lightweight formatter (the FreeRTOS-supplied `vsnprintf`, `intprintf.c`) instead of newlib `sprintf`.

## 6. `sampleCount` shared between ISR and task without `volatile`

**Failure mode**

`sampleCount` is written by the ISR and read by the task, but is not `volatile`. The compiler is free to cache it in a register, or reorder the read relative to other memory operations, so `ProcessTask` can print a stale or wrong count indefinitely. Additionally:

- `sampleCount++` executes even when `xQueueSend` fails (queue full), so the counter claims samples that were dropped.
- The counter is incremented *after* the queue send, so by the time the task prints it, it may reflect samples that haven't been consumed yet — the count doesn't match the sample being printed.

(On Cortex-M4, a 32-bit aligned load/store is atomic, so with `volatile` and a single writer — the ISR — this is safe without critical sections.)

**Fix**

```c
static volatile uint32_t sampleCount;
static volatile uint32_t overrunCount;

void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) == pdTRUE) {
        sampleCount++;          /* count only successfully enqueued samples */
    } else {
        overrunCount++;
    }
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Cleaner alternative: send a small struct `{ uint16_t value; uint32_t count; }` through the queue so each printed sample carries its own sequence number, eliminating the read-after-print mismatch entirely.

## 7. No return-value checks on creation, task, and take calls

**Failure mode**

- `xSemaphoreCreateBinary()` / `xSemaphoreCreateMutex()` and `xQueueCreate()` return **NULL** if the heap cannot supply the object. The code stores NULL and the first `xQueueReceive`/`xSemaphoreTake` dereferences NULL (or trips an internal `configASSERT`), crashing in the task.
- `xTaskCreate()` returns **`pdFAIL`** if the heap is too small for the TCB + stack. The code ignores it, so the task is simply never created, the queue never drains, the ISR fills the queue and drops all samples — a silent "nothing happens" failure.
- `xSemaphoreTake()`'s return value is ignored; with portMAX_DELAY and INCLUDE_vTaskSuspend=1 it can't time out, but if INCLUDE_vTaskSuspend=0 it times out and the code writes to SPI without holding the lock.
- `vTaskStartScheduler()` returning (it normally never returns) means the idle task or the timer task could not be created — the heap is too small. The `for(;;);` after it spins forever with no diagnostics.

**Fix**

Check every handle and assert:

```c
spiLock  = xSemaphoreCreateMutex();
configASSERT(spiLock != NULL);

adcQueue = xQueueCreate(16, sizeof(uint16_t));
configASSERT(adcQueue != NULL);

BaseType_t xCreated = xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
configASSERT(xCreated == pdPASS);

vTaskStartScheduler();

/* Reached only if idle/timer task creation failed */
configASSERT(pdFALSE);   /* or: log error, enter error state */
for (;;) { }
```

Also make sure `configSUPPORT_STATIC_ALLOCATION`/heap size (`configTOTAL_HEAP_SIZE`) is sized for: queue storage, mutex TCB, task TCB + 256-word stack, idle task, and the timer task (if `configUSE_TIMERS == 1`).

Never put calls with side effects inside `configASSERT`: if `configASSERT` is defined empty, the expressions compile out and the side effects (e.g. `xSemaphoreTake`/`xSemaphoreGive`) silently disappear.

## 8. Minor / robustness issues

**`sprintf` → `snprintf`.** Unbounded `sprintf` into a 64-byte buffer is a latent overflow (see also bug 5). Use `snprintf(buf, sizeof buf, ...)`:

```c
int n = snprintf(buf, sizeof buf, "ADC=%u total=%" PRIu32 "\r\n", v, sampleCount);
if (n > 0 && (size_t)n < sizeof buf) {
    SPI_Write(buf, (size_t)n);
}
```

**Format specifiers.** `%u` with `uint16_t` is fine (integer promotion to `int`/`unsigned int`). But `%lu` for `uint32_t` is only correct on platforms where `uint32_t` is `unsigned long` (true on 32-bit ARM toolchains, false elsewhere/portably). The portable form is `<inttypes.h>` and `PRIu32`, as above.

**newlib reentrancy.** newlib's `sprintf` uses global state (strtok, errno, locale) unless FreeRTOS is built with `configUSE_NEWLIB_REENTRANT` and the task links a per-task reentrancy structure. Two tasks formatting strings could race. Either set `configUSE_NEWLIB_REENTRANT`, keep formatting to a single task (as here), or use the FreeRTOS-provided `vsnprintf` (FreeRTOS+CLI / `intprintf.c`), which is fully self-contained.

**Enabling the ADC IRQ before the scheduler starts.** `NVIC_EnableIRQ(ADC_IRQn)` in `main` before `vTaskStartScheduler()` is acceptable *here* because both handles exist by then and `xQueueSendFromISR` is legal before the scheduler starts (nothing is woken; the items just accumulate). But the ordering is fragile: if a conversion completed before `adcQueue` was created, the ISR would send on a NULL handle. Best practice: create the objects first (as here), then configure NVIC priority/grouping, then enable the IRQ, then start the scheduler — and be aware `FromISR` calls before the scheduler runs are safe but cannot yield.

**Clearing the ADC interrupt flag / overrun.** On STM32, reading `ADC1->DR` clears the EOC flag, so a dedicated clear isn't needed — but verify for your IP. Also handle the overrun flag: if OVR is set (data lost because the previous read was too late), clear it by writing 0 to OVR in ADC_SR (the flag is `rc_w0` on STM32F4); the conversion sequence must also be restarted. Count the overrun, otherwise spurious interrupts or a stuck IRQ can result:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;               /* reading DR clears EOC on STM32 */
    if (ADC1->SR & ADC_SR_OVR) {
        overrunCount++;                    /* clear OVR: rc_w0, write 0 to clear */
        ADC1->SR = ~ADC_SR_OVR;           /* rc_w0: write 0 to clear OVR */
        /* conversion sequence must also be restarted */
    }
    /* ... FromISR send ... */
}
```

## Corrected code

```c
#include "FreeRTOS.h"
#include "queue.h"
#include "semphr.h"
#include "task.h"
#include "stm32f4xx.h"
#include <inttypes.h>
#include <stdio.h>
#include <string.h>

static QueueHandle_t      adcQueue;
static SemaphoreHandle_t  spiLock;
static volatile uint32_t  sampleCount;
static volatile uint32_t  overrunCount;

void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val = ADC1->DR;                    /* reading DR clears EOC (STM32) */

    if (ADC1->SR & ADC_SR_OVR) {                /* handle overrun */
        overrunCount++;
        ADC1->SR = ~ADC_SR_OVR;                 /* rc_w0: write 0 to clear OVR */
        /* conversion sequence must also be restarted */
    }

    if (xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken) == pdTRUE) {
        sampleCount++;
    } else {
        overrunCount++;                         /* queue full: drop, never block */
    }

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];
    (void)arg;

    for (;;) {
        if (xQueueReceive(adcQueue, &v, portMAX_DELAY) == pdTRUE) {
            if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
                int n = snprintf(buf, sizeof buf,
                                 "ADC=%" PRIu16 " total=%" PRIu32 " overrun=%" PRIu32 "\r\n",
                                 v, sampleCount, overrunCount);
                if (n > 0 && (size_t)n < sizeof buf) {
                    SPI_Write(buf, (size_t)n);
                }

                xSemaphoreGive(spiLock);
            }
        }
    }
}

int main(void) {
    /* 1) All API-calling interrupts live at or below (numerically >=)
       configMAX_SYSCALL_INTERRUPT_PRIORITY so BASEPRI can mask them. */
    NVIC_SetPriorityGrouping(0);                /* all bits = preemption priority */
    NVIC_SetPriority(ADC_IRQn, 6);              /* unshifted: >= 5, <= 15 (4-bit priority) */

    /* 2) Create kernel objects and check them */
    spiLock = xSemaphoreCreateMutex();          /* created available, with inheritance */
    configASSERT(spiLock != NULL);

    adcQueue = xQueueCreate(16, sizeof(uint16_t));  /* item size matches uint16_t */
    configASSERT(adcQueue != NULL);

    /* 3) Adequate stack: 256 words = 1 KB on Cortex-M4 */
    BaseType_t xCreated = xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    configASSERT(xCreated == pdPASS);

    /* 4) Start the peripheral now that its queue exists.
       FromISR calls before vTaskStartScheduler() are safe (items just queue up). */
    NVIC_EnableIRQ(ADC_IRQn);

    vTaskStartScheduler();

    /* 5) Only reached if the idle/timer task couldn't be created */
    configASSERT(pdFALSE);
    for (;;) { }
}

/* --- FreeRTOSConfig.h requirements (excerpt) --- */
/*
 * #define configMAX_SYSCALL_INTERRUPT_PRIORITY (5 << (8 - __NVIC_PRIO_BITS)) // = 0x50, shifted, as the port expects
 * #define configCHECK_FOR_STACK_OVERFLOW        2
 */

void vApplicationStackOverflowHook(TaskHandle_t xTask, char *pcTaskName) {
    (void)xTask; (void)pcTaskName;
    taskDISABLE_INTERRUPTS();
    for (;;) { }                                /* hook: overflow detected */
}

void vApplicationMallocFailedHook(void) {
    taskDISABLE_INTERRUPTS();
    for (;;) { }                                /* hook: heap exhausted */
}
```

Key changes summary: `xQueueSendFromISR` + `portYIELD_FROM_ISR` (bug 1), NVIC priority >= `configMAX_SYSCALL_INTERRUPT_PRIORITY` with priority grouping 0 (bug 2), mutex instead of empty binary semaphore (bug 3), `sizeof(uint16_t)` queue items (bug 4), 256-word stack + overflow checking (bug 5), `volatile` counters incremented only on success (bug 6), `configASSERT` on every creation/take/give and detection of scheduler-start failure (bug 7), `snprintf` + `PRIu32`/`PRIu16` + IRQ-flag/overrun handling (bug 8).