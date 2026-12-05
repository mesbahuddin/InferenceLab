# FreeRTOS Bug Hunt (Cortex-M4, `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`)

## Bug 1 — Blocking call (`portMAX_DELAY`) from an ISR

```c
void ADC_IRQHandler(void) {
    ...
    xQueueSend(adcQueue, &val, portMAX_DELAY);   // BUG
```

**Failure mode:** No FreeRTOS "FromISR" API may block. `xQueueSend(..., portMAX_DELAY)`
can attempt to block the calling "task" — here it is the interrupt context, which
has no task control block. This corrupts the scheduler state / crashes, or at best
deadlocks. Any API used from an ISR must be of the `...FromISR` family and must use a
finite (normally zero) timeout.

**Fix:** Use `xQueueSendFromISR` with a zero timeout and handle yielding if a task
was unblocked:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    // ... update sampleCount safely (see Bug 4) ...
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

## Bug 2 — ISR priority violates `configMAX_SYSCALL_INTERRUPT_PRIORITY`

```c
NVIC_SetPriority(ADC_IRQn, 0);   // BUG
```

**Failure mode:** `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means any interrupt whose
priority number is *lower* than 5 (numerically higher urgency, e.g. 0) may preempt
FreeRTOS kernel code at any instant. Calling any kernel API from such an interrupt
corrupts kernel data structures (the queue, ready lists, etc.) because the APIs are
only safe to call from interrupts with priority number >= 5.

**Fix:** Set the interrupt to a priority that is *numerically >= 5* (lower or equal
urgency), e.g.:

```c
NVIC_SetPriority(ADC_IRQn, 5);   // allowed to call FreeRTOS FromISR APIs
NVIC_EnableIRQ(ADC_IRQn);
```

(Also note Cortex-M4 priority grouping must leave enough implementable bits so that
priority 5 is representable, and the ADC IRQ must never disable interrupts around
kernel calls.)

## Bug 3 — Queue item-size mismatch

```c
uint16_t val = ADC1->DR;
xQueueSend(adcQueue, &val, ...);          // sending a uint16_t
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // queue items are 4 bytes
```

**Failure mode:** The queue copies 4 bytes per item but the producer supplies a
2-byte object. The queue reads 2 bytes of garbage past `val` (stack contents), and the
consumer reads 4 bytes into a `uint16_t`, overwriting adjacent locals (`v` and part of
`buf`'s storage area / stack). This yields corrupted samples and stack corruption.

**Fix:** Make the sizes match:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

(or store `uint32_t` values if that is intended).

## Bug 4 — `sampleCount` shared between ISR and task without protection

```c
static uint32_t sampleCount;   // written in ISR, read in task
```

**Failure mode:**
- Not declared `volatile`: the compiler may cache it in a register in
  `ProcessTask`/`sprintf`, so the task can read a stale value forever.
- Even with `volatile`, a 32-bit read/write on Cortex-M4 is atomic, but if the
  compiler emits read-modify-write across an interrupt boundary there is still a
  logical race (torn updates on other cores aside). At minimum the ISR write can be
  lost relative to a non-atomic access pattern, and the task's view is unsynchronized.

**Fix:** Declare it `volatile` and, if it must be updated non-atomically or read as a
consistent snapshot, guard access:

```c
static volatile uint32_t sampleCount;

// in ISR: sampleCount++;            // single 32-bit RMW; ok on M4, but:
// in task, take a snapshot inside a critical section or just read the volatile:
uint32_t n = sampleCount;            // atomic 32-bit read on Cortex-M4
```

If the increment were ever split (e.g. 64-bit counter), wrap both ISR increment and
task read in `taskENTER_CRITICAL()/taskEXIT_CRITICAL()` (task) or a simple
interrupt-disable (ISR side).

## Bug 5 — Binary semaphore used as a mutex (no priority inheritance)

```c
spiLock = xSemaphoreCreateBinary();
```

**Failure mode:** A binary semaphore gives no priority inheritance. If a low-priority
task holds the SPI lock and a high-priority task blocks on it, any medium-priority
task that becomes ready preempts the holder, producing unbounded priority inversion —
exactly the scenario mutexes with inheritance exist to prevent. Also, the take
return value is ignored, so the code could call `SPI_Write` without the lock if `take`
were ever changed to a timeout, and giving a binary semaphore that a task already
"holds" is fine but conceptually wrong here.

**Fix:** Use a mutex (requires `configUSE_MUTEXES = 1`), and check the take result:

```c
spiLock = xSemaphoreCreateMutex();

if (xSemaphoreTake(spiLock, portMAX_DELAY) == pdTRUE) {
    ...
    xSemaphoreGive(spiLock);
}
```

## Bug 6 — Task stack far too small

```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:** `usStackDepth` is in *words*; 64 words (256 bytes) must hold the
context, `buf[64]` alone (64 bytes), plus `sprintf`'s internal usage and any library
calls (`SPI_Write`, `strlen`). This will overflow the stack, corrupting adjacent
memory and eventually the task TCB — a classic silent memory-corruption crash.

**Fix:** Size the stack generously for `sprintf` users, e.g.:

```c
configCHECK_FOR_STACK_OVERFLOW = 2;               // catch overflows in debug
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);
```

(and prefer `snprintf(buf, sizeof(buf), ...)` over `sprintf`).

## Bug 7 — No error checking on kernel object creation / handle use

```c
spiLock  = xSemaphoreCreateBinary();
adcQueue = xQueueCreate(16, sizeof(uint32_t));
```

**Failure mode:** If the heap is exhausted, either handle is NULL, and the ISR /
task then dereference a NULL queue — hard fault.

**Fix:** Check both handles before starting the scheduler (and enable the ISR only
after successful creation):

```c
configASSERT(spiLock != NULL && adcQueue != NULL);
```

## Minor / hardware notes

- The ADC handler reads `ADC1->DR` but never clears the ADC end-of-conversion flag or
  sends an EOI. Depending on the peripheral, the IRQ will re-fire immediately
  (interrupt storm) — clear the source flag (and/or write the NVIC EOIR if not using
  automatic stacking) before exiting the handler.
- `buf` is used only inside one task, so that part is fine, but `sprintf` should be
  `snprintf` as a defense-in-depth fix alongside Bug 6.