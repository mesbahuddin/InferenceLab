# FreeRTOS Bug Review (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — ADC interrupt priority is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** On Cortex-M, a numerically *lower* priority number means *higher*
urgency, so priority 0 is *above* (more urgent than) `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`.
This means the ISR can preempt FreeRTOS at any time, including while the scheduler is inside a
critical section. FreeRTOS critical sections on Cortex-M are implemented by masking interrupts
up to `configMAX_SYSCALL_INTERRUPT_PRIORITY`; an interrupt at priority 0 is **not masked**, so
calling `xQueueSend()` from it corrupts kernel data structures (e.g. preempting
`vTaskSwitchContext`/list manipulation mid-update). This is exactly the rule documented as
"ISRs that call FreeRTOS API functions must have a priority number *greater than or equal to*
`configMAX_SYSCALL_INTERRUPT_PRIORITY`."

**Fix:** Set the priority to 5 (or numerically higher):

```c
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); // or 5
```

## Bug 2 — `portMAX_DELAY` used inside an ISR

```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:** `portMAX_DELAY` is only legal in task context. If the queue is full, the ISR
would attempt to block — an ISR can't block. Depending on the port this hangs the CPU, asserts,
or silently corrupts the ready lists. ISR calls must never wait.

**Fix:** Use a zero (or very short) timeout and drop the sample if the queue is full:

```c
if (xQueueSend(adcQueue, &val, 0) != pdTRUE) {
    /* queue full: count the overflow / drop sample */
}
```

(`xQueueSendFromISR` / `xQueueGenericSendFromISR` should also be used explicitly.)

## Bug 3 — Queue item size mismatch (`uint32_t` queue vs `uint16_t` data)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue holds 4-byte items
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, portMAX_DELAY);       // copies 4 bytes from a 2-byte object
...
uint16_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY);      // writes 4 bytes into a 2-byte object
```

**Failure mode:** The queue copies `uxItemSize` (4) bytes per transfer.
`xQueueSend` reads 2 bytes past `val` on the ISR stack, and `xQueueReceive` writes 2 bytes past
`v` in `ProcessTask`'s stack — **stack corruption** in both directions, plus a garbage upper
half-word in the value.

**Fix:** Make everything `uint16_t` (or everything `uint32_t`):

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
uint16_t val = ADC1->DR;
xQueueSendFromISR(adcQueue, &val, NULL);
...
uint16_t v;
xQueueReceive(adcQueue, &v, portMAX_DELAY);
```

## Bug 4 — Interrupt flag never cleared

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ...
}
```

**Failure mode:** The handler never checks the interrupt source or clears the ADC's EOC/DR
status flag. On most ADCs the flag stays asserted, so the ISR re-fires immediately after exit —
an **interrupt storm** that starves every task (the system appears hung). Also, no check of
which flag triggered means unrelated sources would be mishandled.

**Fix:**

```c
void ADC_IRQHandler(void) {
    if (ADC1->SR & ADC_SR_EOC) {          // check the right source
        uint16_t val = ADC1->DR;         // reading DR typically clears EOC
        ...
    }
    // or write the clear bit explicitly on parts where it isn't auto-cleared
}
```

## Bug 5 — Shared `sampleCount` is not `volatile`

```c
static uint32_t sampleCount;   // modified in ISR, read in task
```

**Failure mode:** Without `volatile`, the compiler may cache `sampleCount` in a register or
hoist the load in `ProcessTask`, so `sprintf` can report a stale value; the ISR write may also be
reordered/optimized. (Single writer/single reader of a 32-bit aligned word is otherwise atomic on
Cortex-M4, so `volatile` is the main fix; if more writers were ever added, protect with a
`taskENTER_CRITICAL()` or use an atomic counter.)

**Fix:**

```c
static volatile uint32_t sampleCount;
```

## Bug 6 — Binary semaphore used as a mutex (no priority inheritance)

```c
spiLock = xSemaphoreCreateBinary();
xSemaphoreTake(spiLock, portMAX_DELAY);
```

**Failure mode:** A binary semaphore has no priority-inheritance protocol. If a low-priority task
takes the lock and a high-priority task blocks on it while an intermediate-priority task runs,
classic **priority inversion** occurs (the high task can be delayed by medium tasks indefinitely).
Additionally, a binary semaphore can be "given" by a task that never "took" it, breaking the
mutual-exclusion assumption.

**Fix:** Use a mutex, which includes priority inheritance:

```c
spiLock = xSemaphoreCreateMutex();
if (spiLock == NULL) { /* handle failure */ }
```

## Bug 7 — Task stack far too small (and creation result unchecked)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** 64 on Cortex-M means 64 *words* = 256 bytes. `ProcessTask` alone declares
`buf[64]` (16 words) plus `v`, saved registers, and the call frames for `xQueueReceive`,
`xSemaphoreTake`, `sprintf` (which uses meaningful stack), and `strlen` — almost certainly
overflowing the stack, corrupting adjacent memory/TCB silently. The return value is also ignored,
so a failed creation (`errCOULD_NOT_ALLOCATE_REQUIRED_MEMORY`) goes unnoticed.

**Fix:**

```c
if (xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL) != pdPASS) {
    /* handle allocation failure */
}
// verify at runtime with uxTaskGetStackHighWaterMark()
```

## Bug 8 — No validation of object creation / unchecked API results

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
```

**Failure mode:** If the heap is exhausted, either handle is `NULL`, and the ISR/task will
dereference a null handle — a hard fault (or, worse, undefined behaviour depending on the port's
`configASSERT` settings). `configASSERT` may be disabled in production builds.

**Fix:** Check both handles (and enable `configASSERT` in debug builds):

```c
configASSERT(spiLock != NULL);
configASSERT(adcQueue != NULL);
```

## Summary table

| # | Bug | Fix |
|---|-----|-----|
| 1 | IRQ priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) while calling FreeRTOS API | `NVIC_SetPriority(ADC_IRQn, 5)` |
| 2 | `portMAX_DELAY` inside ISR send | timeout 0, drop on full |
| 3 | Queue item size `uint32_t` vs `uint16_t` data | make all `uint16_t` |
| 4 | ADC interrupt flag never cleared | clear/check flag in handler |
| 5 | `sampleCount` not `volatile` | add `volatile` |
| 6 | Binary semaphore used as mutex | `xSemaphoreCreateMutex()` |
| 7 | 64-word task stack too small; result unchecked | larger stack (e.g. 256 words), check return |
| 8 | NULL handles from create calls unchecked | check/assert handles |