# Bug analysis

## Bug 1 — Blocking FreeRTOS API call from an ISR (`xQueueSend(..., portMAX_DELAY)`)

**Code:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);
    sampleCount++;
}
```

**Failure mode:**
`xQueueSend` with `portMAX_DELAY` can block. Blocking makes no sense in interrupt context — there is no task to suspend and resume, so the behavior is undefined. In practice the ISR will corrupt kernel lists or, worse, if the queue is full it will try to "wait" forever inside the interrupt: the scheduler can never run the consumer, the ADC interrupt keeps firing (or the handler hangs), and the system deadlocks/crashes. `portMAX_DELAY` in an ISR is always a fatal design error.

**Fix:** use the `FromISR` variant, handle a full queue explicitly, and request a yield if a higher-priority task was made ready:
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t hpw = pdFALSE;
    if (xQueueSendFromISR(adcQueue, &val, &hpw) != pdTRUE) {
        /* queue full: drop sample or overwrite oldest — never block */
    }
    sampleCount++;
    portYIELD_FROM_ISR(hpw);
}
```

## Bug 2 — ISR priority 0 is above `configMAX_SYSCALL_INTERRUPT_PRIORITY`

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:**
On Cortex-M, *smaller number = higher priority*. `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means only interrupts with priority number **≥ 5** may call FreeRTOS API functions. This ISR has priority 0, so it can preempt critical sections inside the kernel; when it calls `xQueueSend`, it corrupts FreeRTOS's internal lists/critical-section bookkeeping (assertions, list corruption, hard faults, silent heap/kernel damage).

**Fix:** set the priority numerically ≥ 5 (also check `NVIC_SetPriorityGrouping` so that enough preemption bits exist, and that `configLIBRARY_LOWEST_INTERRUPT_PRIORITY`/`configMAX_SYSCALL...` are consistent in `FreeRTOSConfig.h`):
```c
NVIC_SetPriority(ADC_IRQn, 5);   /* or higher numeric value, e.g. 10 */
```

## Bug 3 — Queue item size mismatch: queue of `uint32_t`, sender/receiver use `uint16_t`

**Code:**
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));   /* 4-byte items */
xQueueSend(adcQueue, &val, ...);                 /* val is uint16_t */
xQueueReceive(adcQueue, &v, ...);                /* v is uint16_t   */
```

**Failure mode:**
Each queue slot holds 4 bytes. Sending a `uint16_t` copies 4 bytes from a 2-byte stack object (reads 2 bytes of stack garbage into the queue). Receiving copies 4 bytes into a 2-byte variable — **stack corruption**: two bytes of `v`'s neighbors (e.g. part of `buf` or the saved frame) get overwritten. Undefined behavior, likely crashes or corrupt data later.

**Fix:** make the queue item size match the actual type:
```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```
and keep the sender/receiver using `uint16_t` (or alternatively make `val`/`v` `uint32_t` to match the queue).

## Bug 4 — Task stack far too small (64 words) for `char buf[64]` + `sprintf`

**Code:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```
with
```c
uint16_t v; char buf[64];
...
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
SPI_Write(buf, strlen(buf));
```

**Failure mode:**
On Cortex-M port the stack depth is in **words** (4 bytes), so 64 words = 256 bytes total. `buf[64]` alone is 16 words, plus local variables, the `sprintf` implementation (which uses significant stack — newlib's `vsnprintf` can use 100+ bytes), `SPI_Write` and the call frames, plus the RTOS context. This will overflow the task stack → corrupts the next task's memory or hits the stack-overflow check / hard fault.

**Fix:** give the task a realistic stack and avoid `sprintf` on tiny systems, or size the buffer to what is actually needed:
```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  /* 1 KiB, tune to needs */
```
Also: the formatted string is at most ~30 chars, so `char buf[32]` suffices; `SPI_Write`/`strlen` usage is otherwise fine. Enable `configCHECK_FOR_STACK_OVERFLOW` to verify.

## Bug 5 — Unsynchronized access to `sampleCount` (race condition)

**Code:**
```c
/* ISR */          sampleCount++;
/* task */         sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:**
`sampleCount` is written by the ISR and read by the task. A 32-bit aligned read is atomic on Cortex-M4, so the task won't see a torn value, but it can observe a value that is inconsistent with the sample just received (off-by-one between the queued value and the count), which makes the log wrong. If the task were ever to increment it too (or if the compiler emitted a non-atomic read-modify-write pattern anywhere), you'd get lost updates.

**Fix:** either protect the access, or — since only the ISR writes — read it inside a short critical section, or simply increment `sampleCount` **before** queuing and pass it as part of the message. Minimal robust fix:
```c
/* task */
uint32_t n;
taskENTER_CRITICAL();
n = sampleCount;
taskEXIT_CRITICAL();
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, n);
```
(In the ISR, a plain `sampleCount++` is safe as long as no other writer exists.)

## Bug 6 (design weakness) — Binary semaphore used as a mutual-exclusion lock

**Code:**
```c
spiLock = xSemaphoreCreateBinary();
xSemaphoreTake(spiLock, portMAX_DELAY); ... xSemaphoreGive(spiLock);
```

**Failure mode:**
As written only one task uses the lock, so it works, but a binary semaphore has no **priority inheritance**: as soon as a second task contends for SPI, a high-priority task can be blocked indefinitely behind a low-priority task that holds the bus (priority inversion), a classic FreeRTOS pitfall. Also `SPI_Write` inside the critical region holds the "lock" for a long, non-deterministic time.

**Fix:** use a mutex, which implements priority inheritance:
```c
spiLock = xSemaphoreCreateMutex();
```
(The take/give here are from task context, so that part is legal.)

## Minor notes

- `sprintf`/`%lu`: fine on 32-bit ARM (`uint32_t` == `unsigned long` is 32-bit); prefer `snprintf` as a defensive habit (see Bug 4).
- The trailing `for(;;);` after `vTaskStartScheduler()` is dead code in normal operation — harmless, kept as a safety net for scheduler-start failure.
- If the queue can legitimately overflow (ADC faster than the consumer), the ISR must decide a policy (drop newest or overwrite oldest via `xQueueOverwriteFromISR`), never block — covered in Bug 1's fix.

## Summary table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend(..., portMAX_DELAY)` in ISR | Critical — deadlock/corruption |
| 2 | ISR priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | Critical — kernel corruption |
| 3 | Queue item size `uint32_t` vs `uint16_t` payload | Critical — stack corruption |
| 4 | Task stack 64 words with 64-byte buffer + `sprintf` | High — stack overflow |
| 5 | Unprotected shared `sampleCount` | Low — inconsistent counts |
| 6 | Binary semaphore instead of mutex for SPI lock | Design — priority inversion risk |