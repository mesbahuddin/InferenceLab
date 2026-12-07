# FreeRTOS Bug Hunt — findings

Program under review: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`.
(Locations below quote the offending statement from TASK.md, where the code starts at line 6.)

## Bugs

1. **ISR calls `xQueueSend()` with `portMAX_DELAY` (`xQueueSend(adcQueue, &val, portMAX_DELAY);`)** — *Critical*
   A FreeRTOS API function must never block inside an interrupt. `portMAX_DELAY` in an ISR is undefined behavior: if the queue is full, the "waiting" logic would block the interrupt context, which can corrupt scheduler state or hang the CPU. FreeRTOS explicitly forbids `portMAX_DELAY` from ISRs.
   **Fix:** In the ISR use the `...FromISR` API variants. Note that these have *no timeout parameter* — the third argument of `xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken)` is a `BaseType_t *` that the API sets to `pdTRUE` if a higher-priority task was unblocked; FromISR calls never block by definition.

2. **ISR calls non-`FromISR` API functions (`xQueueSend(adcQueue, &val, portMAX_DELAY);`)** — *Critical*
   Even with a valid timeout, `xQueueSend()` (the task version) is not re-entrant-safe against interrupts; it can be interrupted mid-update by the same or another ISR, corrupting queue internals. Any FreeRTOS call from an ISR must use the `FromISR` variant.
   **Fix:** `xQueueSendFromISR()` (and `xSemaphoreGiveFromISR()` if the ISR ever gave the semaphore).

3. **No `portYIELD_FROM_ISR()` after the ISR send (ISR body)** — *High*
   If `xQueueSendFromISR()` unblocked a higher-priority task, the ISR must request a context switch so the task runs before exiting the interrupt. Without it, the ready task is not scheduled until the next tick or another interrupt, adding latency and violating the "yield from ISR" contract.
   **Fix:** Capture `BaseType_t xHigherPriorityTaskWoken = pdFALSE;`, pass `&xHigherPriorityTaskWoken` to the send, and call `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at the end.

4. **ADC interrupt priority set to 0 (`NVIC_SetPriority(ADC_IRQn, 0);`)** — *Critical*
   On Cortex-M, numerically *lower* priority numbers mean *higher* actual priority. With `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, any ISR with NVIC priority < 5 (here 0) runs at a priority that FreeRTOS has declared "above" the kernel-safe threshold — interrupts at that level are never masked by `taskENTER_CRITICAL_FROM_ISR()`. Calling FreeRTOS queue functions from such an ISR races with kernel code and corrupts data structures (the queue is not protected).
   With `configASSERT` enabled, the Cortex-M port actually catches this: the FromISR APIs call `vPortValidateInterruptPriority()`, which asserts (`configASSERT`) that the currently-executing interrupt's priority is numerically ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`. As written, the very first `xQueueSend()` from this priority-0 ISR would trip that assert (once the code is converted to a FromISR call) — i.e., a deliberate crash in debug builds, silent corruption in release builds where `configASSERT` is empty.
   **Fix:** `NVIC_SetPriority(ADC_IRQn, 5);` — or any value numerically ≥ 5 and ≤ the lowest priority supported by the implemented priority bits. Typical Cortex-M4 parts such as the STM32F4 implement 4 priority bits (`__NVIC_PRIO_BITS = 4`), giving a valid range of 0–15; any value in 5…15 therefore keeps the interrupt masked while kernel critical sections run. Two Cortex-M details:
   - The NVIC priority grouping must be configured so that *all* implemented priority bits are preemption (group) priority bits, with zero subpriority bits. In the STM32 HAL that constant is `NVIC_PRIORITYGROUP_4` (4 preemption bits, 0 subpriority bits on a 4-bit-priority part) — **not** `NVIC_PRIORITYGROUP_0`, which means the opposite: 0 preemption bits, all bits subpriority. Equivalently, in raw CMSIS the call is `NVIC_SetPriorityGrouping(0)`, since the CMSIS grouping argument counts *subpriority* bits used in the AIRCR PRIGROUP field (argument 0 = all bits preemption). Otherwise part of the numeric value is subpriority and the preemption level is shifted, breaking the ≥ 5 relationship.
   - `NVIC_SetPriority()` takes the **unshifted** priority value — the hardware shift (applied by the NVIC based on `__NVIC_PRIO_BITS`) is handled for you. So passing `5` (or any value up to the maximum for the implemented bits) is the correct way to request preemption priority 5.

5. **Binary semaphore created *empty* — first `xSemaphoreTake()` blocks forever (`spiLock = xSemaphoreCreateBinary();`)** — *Critical*
   Per the FreeRTOS documentation, `xSemaphoreCreateBinary()` creates the semaphore in the **empty (not available)** state. Nothing in the program ever gives it, so the first time `ProcessTask` reaches `xSemaphoreTake(spiLock, portMAX_DELAY)` (`xSemaphoreTake(spiLock, portMAX_DELAY);`), the take blocks forever: `SPI_Write()` never runs, the queue drains but is never serviced, and data stops flowing after the first sample.
   **Fix:** Create the object in the "available" state — either immediately `xSemaphoreGive(spiLock)` after creation (hacky but valid), or better, use `spiLock = xSemaphoreCreateMutex();`, which starts given/available. A **mutex** is also the right primitive here in the first place: a binary semaphore has no priority-inheritance mechanism, so a high-priority task blocked on `spiLock` can be held off indefinitely by a low-priority task that also needs the bus (classic **priority inversion**, up to unbounded inversion if a medium-priority task preempts the holder). `xSemaphoreCreateMutex()` implements the priority-inheritance protocol, temporarily boosting the holder's priority so inversion is bounded. (If the lock must also be usable from an ISR, use a counting/binary semaphore created-and-given, plus the `FromISR` give.)

6. **Queue item size mismatch: created with `sizeof(uint32_t)` but `uint16_t` items sent/received (`xQueueCreate(16, sizeof(uint32_t));` vs `uint16_t val` / `uint16_t v`)** — *High*
   The queue is created with 4-byte items (`xQueueCreate(16, sizeof(uint32_t))`), but the ISR passes a pointer to a `uint16_t` (`&val`, 2 bytes) and the task receives into a `uint16_t`. The queue copies 4 bytes from a 2-byte object — it reads 2 bytes past `val` (stack over-read) and the receiver overwrites 2 bytes past `v` in the task's frame. This is memory corruption / garbage data.
   **Fix:** Make them consistent: `xQueueCreate(16, sizeof(uint16_t))` (with `uint16_t` payload), or use `uint32_t` everywhere.

7. **`sampleCount` shared between ISR and task without `volatile` (`static uint32_t sampleCount;`)** — *High*
   The variable is modified in the ISR and read in the task, but declared without `volatile`. The compiler may cache it in a register (e.g., hoist the read outside the task loop, or the `sprintf` argument may be optimized), so the task can read a stale value forever.
   **Fix:** Declare `static volatile uint32_t sampleCount;`.

8. **Race / inconsistency on `sampleCount` (`sampleCount++;` after the send, `sprintf(... total=%lu ..., sampleCount)`)** — *Medium*
   `sampleCount++` in the ISR happens *after* the queue send, and it's a non-atomic read-modify-write if ever touched from both contexts. Since only the ISR writes and the task only reads a 32-bit word, the read itself is atomic on Cortex-M — but with `volatile` added and the increment moved *before* the send (or accepted as "count so far"), the task always sees a count that includes the sample it just dequeued. As written, the task can print `total=` values that don't include the current sample.
   **Fix:** `volatile` declaration; increment `sampleCount` before the queue send in the ISR so the task never observes a count missing an already-sent sample. (If both contexts ever wrote it, protect with a critical section.)

9. **Return value of `xQueueSendFromISR()` not checked (ISR body)** — *Medium*
   If the queue is full (16 samples with no consumer), the send silently fails and samples are dropped with no indication. Even at zero wait you should check the result (and optionally count/flag overruns).
   **Fix:** Check the `pdPASS`/`errQUEUE_FULL` result; e.g., count dropped samples or set an overrun flag.

10. **Return values of `xSemaphoreCreateBinary()` and `xQueueCreate()` not checked (`spiLock = xSemaphoreCreateBinary(); adcQueue = xQueueCreate(...)`)** — *Medium*
    Both return `NULL` if heap allocation fails. Passing `NULL` to `xQueueSend`/`xSemaphoreTake` triggers an assert or hard fault. `main()` also never checks `xTaskCreate()`.
    **Fix:** Check all three handles for `NULL` (e.g., `configASSERT(...)` or an error loop) before starting the scheduler.

11. **`xTaskCreate()` return value not checked (`xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);`)** — *Medium*
    If creation fails (insufficient heap — likely, see bug 12), `vTaskStartScheduler()` starts with no application tasks and `ProcessTask` never runs; the failure is invisible.
    **Fix:** Check `xTaskCreate(...) == pdPASS` and handle failure. (Do the check on the returned value — do not wrap the call itself in `configASSERT`; in release builds that compiles the assertion to nothing and the side effect — creating the task — disappears with it. See the corrected program below.)

12. **Task stack size 64 — far too small (`xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);`)** — *High*
    On Cortex-M ports the stack depth argument is in `StackType_t` units (32-bit words), so 64 = 256 bytes. `ProcessTask` alone has `char buf[64]` (64 B) plus `v`, the loop frame, and then calls `sprintf()`, which uses substantial stack (tens of bytes to >100 B depending on libc), plus `SPI_Write`, plus the ISR can nest and push a full hardware + RTOS context (registers, possibly FPU) onto this stack. Overflow silently corrupts adjacent memory/heap.
    **Fix:** Use a realistically sized stack, e.g. `xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);` (1 KB), verified with `uxTaskGetStackHighWaterMark()`.

13. **`sprintf()` used instead of `snprintf()` (`sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);`)** — *Medium*
    `sprintf(buf, "ADC=%u total=%lu\r\n", ...)` has no bound. With `uint32_t sampleCount` growing large, the output can approach/exceed the 64-byte buffer (worst case ~30 chars here, but the pattern is unsafe and any future field growth overflows silently).
    **Fix:** `snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, (unsigned long)sampleCount);` and send `strlen(buf)`.

14. **Format string `%lu` for `uint32_t` (`sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);`)** — *Low*
    On ARM 32-bit EABI toolchains `uint32_t` is `unsigned long` in newlib but `unsigned int` in some other libs; `%u` vs `%lu` mismatch is at best undefined-ish formatting, at worst garbage.
    **Fix:** Cast explicitly: `(unsigned long)sampleCount` with `%lu` (as shown in bug 13), or `%u` with a matching cast.

15. **Missing headers / prototypes (whole file)** — *Medium*
    The code uses `QueueHandle_t`, `SemaphoreHandle_t`, `xQueueCreate`, `xTaskCreate`, `vTaskStartScheduler` without `#include "FreeRTOS.h"`, `"task.h"`, `"queue.h"`, `"semphr.h"`; `strlen` needs `<string.h>`; `sprintf` needs `<stdio.h>`; `NVIC_SetPriority`/`NVIC_EnableIRQ` need the device CMSIS header. In C99+, implicit declarations of `xQueueCreate` etc. return `int`, truncating the 32-bit handle — subtle corruption.
    **Fix:** Include `FreeRTOS.h` first, then `task.h`, `queue.h`, `semphr.h`, plus `<stdio.h>`, `<string.h>` and the CMSIS device header.

16. **ISR does not clear the ADC interrupt source (`uint16_t val = ADC1->DR;`)** — *Medium*
    Reading `ADC1->DR` alone may not clear the peripheral's interrupt/latch flag (depends on the ADC). If the flag stays set, the ISR re-fires immediately forever, starving all tasks — a classic "interrupt storm".
    **Fix:** Clear the appropriate ADC status/flag register (e.g., EOC/ready clear) in the ISR before returning.

17. **`SPI_Write()` used without a prototype (`SPI_Write(buf, strlen(buf));`)** — *Low*
    Implicit declaration means the compiler assumes `int SPI_Write()` and may mis-convert the length argument.
    **Fix:** Provide a proper prototype/declaration before use.

18. **Task priority 2 assumed valid; no check against `configMAX_PRIORITIES` (`xTaskCreate(..., 2, ...)`)** — *Low*
    If `configMAX_PRIORITIES <= 2`, `xTaskCreate` fails or asserts. Not a bug in isolation, but worth guarding alongside the `xTaskCreate` return check (bug 11).

## Corrected program

```c
#include <stdio.h>
#include <string.h>
#include "FreeRTOS.h"
#include "task.h"
#include "queue.h"
#include "semphr.h"
#include "adc_driver.h"   /* CMSIS/device header: ADC1, ADC_IRQn, SPI_Write prototype */

/* Prototype for the driver function used by the task. */
extern void SPI_Write(const char *data, uint32_t len);

static QueueHandle_t adcQueue;
static SemaphoreHandle_t spiLock;
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    uint16_t val;
    BaseType_t sent;

    /* Clear the ADC end-of-conversion flag (device-specific). */
    ADC1->SR = ~ADC_SR_EOC;
    val = (uint16_t)ADC1->DR;

    /* Count the sample first so the task never sees a total that
       is missing an already-queued sample. */
    sampleCount++;

    /* ISR-safe API. There is no timeout argument; FromISR calls never
       block. The third argument receives pdTRUE if a higher-priority
       task was unblocked, which we then yield from. */
    sent = xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    (void)sent;  /* optionally track pdPASS vs errQUEUE_FULL overruns */

    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}

void ProcessTask(void *arg) {
    uint16_t v;
    char buf[64];

    (void)arg;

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

int main(void) {
    BaseType_t xCreated;

    /* A mutex starts in the "given" (available) state, so the first
       xSemaphoreTake() in ProcessTask does not block forever (a binary
       semaphore is created *empty*), and priority inheritance protects
       against priority inversion on the shared SPI bus. */
    spiLock  = xSemaphoreCreateMutex();
    adcQueue = xQueueCreate(16, sizeof(uint16_t));

    /* Check creation results. configASSERT() alone is not enough: it is
       compiled out in release builds. */
    if ((spiLock == NULL) || (adcQueue == NULL)) {
        for (;;) { /* allocation failed: halt or reset */ }
    }

    /* Priority grouping must give all implemented priority bits to the
       preemption (group) priority: NVIC_PRIORITYGROUP_4 in STM32 HAL
       (4 preemption bits, 0 subpriority), NOT NVIC_PRIORITYGROUP_0
       (which means 0 preemption bits — the opposite). The equivalent
       raw CMSIS call is NVIC_SetPriorityGrouping(0). */
    NVIC_SetPriorityGrouping(0);

    /* NVIC_SetPriority takes the UNSHIFTED value; 5 (or any value up to
       the lowest priority for the implemented bits — 15 with
       __NVIC_PRIO_BITS == 4, as on STM32F4 Cortex-M4 parts) is
       >= configMAX_SYSCALL_INTERRUPT_PRIORITY, so this ISR is masked
       inside kernel critical sections. */
    NVIC_SetPriority(ADC_IRQn, 5);
    NVIC_EnableIRQ(ADC_IRQn);

    /* Stack size is in words (StackType_t) on Cortex-M; 256 words = 1 KB.
       The side-effecting call is made unconditionally; only the *result*
       is asserted/checked — never put xTaskCreate() inside configASSERT(),
       which vanishes entirely in release builds. */
    xCreated = xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
    configASSERT(xCreated == pdPASS);
    if (xCreated != pdPASS) {
        for (;;) { /* task creation failed: halt or reset */ }
    }

    vTaskStartScheduler();

    /* Should never get here. */
    for (;;) { }
}
```
