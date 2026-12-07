# FreeRTOS Bug Report (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — FreeRTOS API called from an ISR at too-high priority

**Bug:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```
The ADC ISR runs at priority **0**, which is *more urgent* (numerically lower) than `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`. FreeRTOS kernels on Cortex-M mask interrupts at priority 5+ inside critical sections; an ISR at priority 0 is **never masked**, so it can preempt a task or another ISR in the middle of a kernel data-structure update (e.g. `xQueueSend` manipulating a queue's list). This corrupts the queue/ready lists → crashes, lost items, scheduler corruption. Calling *any* FreeRTOS "FromISR" API from a priority < 5 interrupt is illegal.

**Failure mode:** non-deterministic kernel corruption/deadlock, usually only under load or when an interrupt hits inside a critical section.

**Fix:** set the ISR priority numerically ≥ 5 (remember Cortex-M priorities occupy the top bits of the register; "5" must be shifted according to the implemented priority bits):
```c
NVIC_SetPriority(ADC_IRQn, 5);   // least urgent that may call FromISR APIs
```
and use the `...FromISR` API variants (see Bug 2).

## Bug 2 — Blocking call (`portMAX_DELAY`) inside an ISR, and wrong API variant

**Bug:**
```c
xQueueSend(adcQueue, &val, portMAX_DELAY);   // inside ADC_IRQHandler
```
Two problems:
1. ISRs must **never block**. If the queue is full, `portMAX_DELAY` in an ISR causes a config check failure / hard fault, or a permanent hang (FreeRTOS explicitly forbids blocking in interrupt context).
2. The plain `xQueueSend` is not the interrupt-safe variant; the ISR must use `xQueueSendFromISR` (plus `portYIELD_FROM_ISR` if a higher-priority task was unblocked).

**Failure mode:** if the producer outpaces the consumer (16-deep queue overflows), the ISR blocks forever → system hang; even when it "works," the non-FromISR call races with the kernel.

**Fix:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t woken = pdFALSE;

    if (xQueueSendFromISR(adcQueue, &val, &woken) != pdPASS) {
        /* queue full: drop or overwrite — never block */
    }
    if (woken) {
        portYIELD_FROM_ISR(woken);
    }
    ADC1->SR = 0;          /* clear the interrupt flag (Bug 6) */
}
```

## Bug 3 — Queue item size mismatch

**Bug:**
```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);                 // sends 2 bytes
adcQueue = xQueueCreate(16, sizeof(uint32_t));   // queue slots are 4 bytes
```
`xQueueSend` copies `uxQueueMessageSize` (4) bytes from `&val`, so it reads **2 bytes past the ISR's stack object**, and the task receives a 32-bit value whose upper half is garbage. `configASSERT` may also catch this in debug builds.

**Failure mode:** garbage ADC readings; stack over-read (undefined behaviour).

**Fix — make producer and consumer types consistent:**
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
// ... xQueueReceive(adcQueue, &v /* uint16_t */, portMAX_DELAY);
```
(or send/receive a `uint32_t` on both ends).

## Bug 4 — Unprotected shared variable `sampleCount` (and not `volatile`)

**Bug:**
```c
static uint32_t sampleCount;              // modified by ISR, read by task
ADC_IRQHandler: sampleCount++;            // read-modify-write in ISR
ProcessTask:    sprintf(..., sampleCount) // read in task
```
Two distinct issues:
1. **Race:** if the task's read (`sprintf`) is interrupted by the ISR, the counter can be lost or, more subtly, the task formats an inconsistent snapshot. More importantly, `sampleCount++` is not atomic across contexts.
2. **Missing `volatile`:** the compiler may hoist/cache the value in the task loop, so the task can never observe ISR updates.

**Failure mode:** lost updates / stale or torn counter values; optimisation-dependent behaviour.

**Fix:**
```c
static volatile uint32_t sampleCount;

/* ISR: 32-bit aligned writes are atomic on Cortex-M, but protect anyway if the
   task does read-modify-write; here the task only reads, so a critical
   section around the read is enough to get a consistent snapshot: */
taskENTER_CRITICAL();               // masks priority >= 5 (legal in task ctx)
uint32_t total = sampleCount;
taskEXIT_CRITICAL();
sprintf(buf, "ADC=%u total=%lu\r\n", v, (unsigned long)total);
```
(If `sampleCount++` in the ISR ever raced with a task-side increment, both sides would need the same critical section.)

## Bug 5 — Task stack far too small

**Bug:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```
`ProcessTask` has a 64-byte buffer **plus** `sprintf` (which uses substantial stack internally) **plus** `SPI_Write` plus RTOS context saving. On Cortex-M, the size is in *words* (4 bytes), so 64 words = 256 bytes — not enough. `sprintf` alone can blow this.

**Failure mode:** stack overflow → corruption of adjacent memory / next task's TCB, hard fault, `configASSERT` stack-high-water failure.

**Fix:**
```c
configASSERT(xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) == pdPASS);
```
(Also: never use `sprintf` blindly on embedded targets; `snprintf(buf, sizeof(buf), ...)` is safer.)

## Bug 6 — ADC interrupt flag not cleared in the ISR

**Bug:** the handler reads `ADC1->DR` but never clears the ADC interrupt/event flag.

**Failure mode:** the ISR re-fires immediately and forever → the ADC ISR monopolises the CPU; the scheduler never runs lower-priority work (live-lock).

**Fix:** clear the source flag in the handler, e.g.
```c
ADC1->SR = ~ADC_FLAG_EOC;   /* clear end-of-conversion flag (device-specific) */
```

## Bug 7 — No NULL checks on kernel object creation (robustness)

**Bug:**
```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```
If heap allocation fails, the handles are `NULL` and the ISR/task will dereference them.

**Fix:**
```c
configASSERT(spiLock  != NULL);
configASSERT(adcQueue != NULL);
configASSERT(xTaskCreate(ProcessTask, "proc", 512, NULL, 2, NULL) == pdPASS);
```

## Minor notes (not counted as bugs but worth fixing)

- `%lu` for `uint32_t` (`unsigned int` on ARM): cast explicitly — `sprintf(buf, "ADC=%u total=%lu\r\n", (unsigned)v, (unsigned long)total);`
- A binary semaphore works as a mutex here only because the task never blocks while holding it recursively; consider `xSemaphoreCreateMutex()` if priority inheritance is ever needed.
- `main`'s trailing `for(;;);` is dead code (the scheduler never returns unless `configASSERT` fails) — harmless.

## Summary table

| # | Bug | Fix |
|---|-----|-----|
| 1 | ISR priority 0 < 5 calls RTOS API | `NVIC_SetPriority(ADC_IRQn, 5)` |
| 2 | `portMAX_DELAY` + non-FromISR call in ISR | `xQueueSendFromISR(..., 0)`, `portYIELD_FROM_ISR` |
| 3 | Queue created 4-byte slots, 2-byte items sent | `xQueueCreate(16, sizeof(uint16_t))` |
| 4 | Shared `sampleCount` unprotected, not `volatile` | `volatile` + critical section for consistent reads |
| 5 | Task stack 64 words with `sprintf` + 64-byte buf | ~512 words, `snprintf`, check `xTaskCreate` result |
| 6 | ADC interrupt flag never cleared | Clear the flag in the ISR |
| 7 | No NULL/assert checks on object creation | `configASSERT` on handles |
