# FreeRTOS Bug Review

Config assumptions: Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` (FreeRTOS uses 4 priority bits; numerically **lower number = higher priority**).

## Bug 1 — Wrong API in the ISR: `xQueueSend` instead of `xQueueSendFromISR`

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);   // ILLEGAL
}
```

**Failure mode:** `xQueueSend()` is a *task-level* API. It tries to put the calling "task" on a blocked list and invoke the scheduler from interrupt context. Inside an ISR there is no TCB for the "current task", so this corrupts the ready/blocked lists, the critical-section nesting counter, and typically hard-faults or wedges the scheduler on the first ADC sample. `portMAX_DELAY` (a negative block time) is additionally illegal in any interrupt — interrupts can never block.

**Fix:** use the `FromISR` variant with a zero timeout and yield if a task was woken:

```c
void ADC_IRQHandler(void) {
    BaseType_t woken = pdFALSE;
    uint16_t val = ADC1->DR;
    if (xQueueSendToBackFromISR(adcQueue, &val, &woken) != pdTRUE) {
        /* queue full: sample dropped — count/flag it */
    }
    portYIELD_FROM_ISR(woken);
}
```

## Bug 2 — ISR priority above the kernel-safe threshold (`NVIC priority 0` vs `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:** Priority 0 means this interrupt preempts *everything*, including FreeRTOS critical sections (`taskENTER_CRITICAL` masks interrupts at `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` only). Any interrupt with priority numerically **lower than 5** may not call any FreeRTOS API — doing so can corrupt kernel lists, and the ISR can preempt the kernel mid-update (e.g. while `xQueueSendFromISR` manipulates a list that a critical section is also editing). Symptom: random list corruption / assert in `prvYieldIfNeeded`.

**Fix:** set the ADC interrupt to priority ≥ 5 (numerically), e.g. 5, and do it while the interrupt is disabled and before enabling it:

```c
NVIC_DisableIRQ(ADC_IRQn);
NVIC_SetPriority(ADC_IRQn, configMAX_SYSCALL_INTERRUPT_PRIORITY); /* 5 */
NVIC_EnableIRQ(ADC_IRQn);
```

(Also confirm ` NVIC_PRIORITYGROUP_4` grouping so all 4 bits are implemented priority.)

## Bug 3 — Queue item-size mismatch (`uint32_t` queue, `uint16_t` items)

```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // 4-byte slots
...
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                 // 2-byte object copied
```

**Failure mode:** Each queue slot is 4 bytes but only 2 are written. `xQueueReceive(adcQueue, &v, ...)` copies a full 4-byte slot into a 2-byte variable (overflowing `v` into adjacent stack) and the remaining 2 bytes of the slot are uninitialized garbage — the reader sees corrupt/indeterminate values, and stack corruption occurs on the receive copy.

**Fix:** make the sizes match (and prefer `sizeof(uint16_t)` since that's the sensor resolution):

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

## Bug 4 — Binary semaphore starts "taken": first `xSemaphoreTake` blocks forever

```c
spiLock = xSemaphoreCreateBinary();
...
xSemaphoreTake(spiLock, portMAX_DELAY);          // first call deadlocks
```

**Failure mode:** `xSemaphoreCreateBinary()` creates the semaphore **empty (unavailable)**. The first `xSemaphoreTake(spiLock, portMAX_DELAY)` in `ProcessTask` blocks forever — no code ever gives it — so no SPI output is ever produced.

**Fix:** initialize it by giving it once, or (better) use a mutex for a resource lock, which also provides priority inheritance and avoids unbounded priority inversion on the shared SPI bus:

```c
spiLock = xSemaphoreCreateMutex();   // or:
// spiLock = xSemaphoreCreateBinary();
// xSemaphoreGive(spiLock);          // make it available initially
```

## Bug 5 — Unprotected shared variable `sampleCount` (ISR/task race)

```c
static uint32_t sampleCount;
void ADC_IRQHandler(void)  { ... sampleCount++; }              // read-modify-write in ISR
void ProcessTask(void *arg){ ... sprintf(buf, "... total=%lu", sampleCount); }
```

**Failure mode:** `sampleCount++` is a non-atomic read-modify-write. The ISR can fire in the middle of the task's read in `sprintf`, and the ISR increment can be interleaved with other RMW updates — lost updates and torn values. `taskENTER_CRITICAL` cannot fix this as written because the ADC IRQ (priority 0) is not masked by critical sections (see Bug 2), so even a critical section in the ISR wouldn't protect the task's read.

**Fix:** make it `volatile` and protect *both* accesses with a critical section — which is only correct once the ISR is re-prioritized to ≥ 5:

```c
static volatile uint32_t sampleCount;

void ADC_IRQHandler(void) {
    ...
    taskENTER_CRITICAL();          // legal now that IRQ priority >= 5
    sampleCount++;
    taskEXIT_CRITICAL();
}

/* in ProcessTask */
uint32_t total;
taskENTER_CRITICAL();
total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
```

## Bug 6 — Task stack far too small (64 words vs `buf[64]` + `sprintf`)

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
...
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:** The stack size is 64 *words* = 256 bytes. The frame alone needs `buf[64]` + `v` + saved registers, and `sprintf` (especially with `%u`/`%lu` formatting) consumes a large amount of additional stack (often 100+ bytes). The task overflows its stack, corrupting the next stack region / TCB — memory corruption, crashes, or silent data damage that's hard to debug.

**Fix:** give the task an adequate stack (e.g. 256–512 words) and/or shrink the buffer / use `snprintf`:

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, TASK_PRIO, &xHandle);
...
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, (unsigned long)total);
```

Also check the return value of `xTaskCreate` / `xQueueCreate` / `xSemaphoreCreate...` and handle `NULL`.

## Bug 7 — Task priority may violate the syscall-safe NVIC mapping

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** In the Cortex-M port, a task's FreeRTOS priority is mapped to an NVIC base priority. With `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, any task that calls FreeRTOS API functions must run at an NVIC priority numerically ≥ 5 (i.e. not a "high priority" task). Task priority 2 (a high application priority) can map to an NVIC priority below 5 — such a task calling `xQueueReceive`/`xSemaphoreTake`/`xSemaphoreGive` is illegal and races with the ADC ISR / critical sections, and the ISR can't safely preempt it while it holds `spiLock`.

**Fix:** choose a task priority low enough that its mapped NVIC priority is ≥ 5 (check `configMAX_SAFE_CALL_PRIORITY`-style limits for your port, e.g. a task priority ≤ `configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY`-derived maximum), and document the mapping. E.g. if the port allows priorities 0–(15−5), keep `ProcessTask` in that range.

## Minor issues

- **Format specifier:** `sampleCount` is `uint32_t` (`unsigned int`, not `unsigned long`, on Cortex-M ARM); `%lu` is technically a mismatch — cast: `(unsigned long)`.
- **Queue overflow silently ignored:** if `ProcessTask` falls behind, `xQueueSendFromISR` fails; drop the sample explicitly and count overruns rather than losing them silently.
- **`SPI_Write` inside the task while holding a binary (non-inheritance) semaphore** can cause unbounded priority inversion — another reason to prefer a mutex (Bug 4).
- Setting the NVIC priority before enabling the IRQ is fine, but it should be paired with `NVIC_DisableIRQ` around the change (already enabled here at boot, so harmless — still good practice).

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` with `portMAX_DELAY` in ISR | Critical — kernel corruption on first IRQ |
| 2 | ISR priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | Critical — API calls from ISR illegal, no critical-section protection |
| 3 | Queue slot 4 bytes vs `uint16_t` item | High — corrupt data + stack overflow on receive |
| 4 | Binary semaphore starts unavailable | High — first `take` deadlocks forever |
| 5 | Unprotected `sampleCount` shared IRQ/task | High — lost updates / torn reads |
| 6 | 64-word task stack with `buf[64]` + `sprintf` | High — stack overflow |
| 7 | Task priority 2 may map above the syscall threshold | Medium/High — unsafe API calls, priority inversion |