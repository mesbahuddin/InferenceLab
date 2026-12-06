# FreeRTOS Bug Analysis

## Bug 1: Using `xQueueSend` from an ISR (non-ISR API call)

**Code:**
```c
xQueueSend(adcQueue, &val, portMAX_DELAY);
```

**Failure mode:**
`xQueueSend` is a task-level (blocking) API call. It must **never** be called from an interrupt service routine. It can enter a critical section, perform context switches, or block indefinitely — all of which corrupt the scheduler state when executed in ISR context. Using `portMAX_DELAY` from an ISR is especially dangerous because the scheduler has no way to "wait" inside an interrupt.

**Fix:**
Use the ISR-safe variant `xQueueSendFromISR` with a timeout of `0`, and handle any higher-priority task woken by the queue operation:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

---

## Bug 2: `sampleCount++` is not atomic — race condition between ISR and task

**Code:**
```c
// In ISR:
sampleCount++;

// In task:
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:**
`sampleCount++` is a read-modify-write operation (load, add, store). If the ISR fires in the middle of the task's `sprintf` reading `sampleCount`, or if the task ever writes to it concurrently, the count can be corrupted. On Cortex-M4, a simple `++` is not guaranteed atomic.

**Fix:**
Use a critical section to protect the increment:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    taskENTER_CRITICAL();
    sampleCount++;
    taskEXIT_CRITICAL();

    BaseType_t xHigherPriorityTaskWoken = pdFALSE;
    xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
    portYIELD_FROM_ISR(xHigherPriorityTaskWoken);
}
```

Or use `volatile` and/or an atomic operation if the value is only ever incremented and read (declare `sampleCount` as `volatile uint32_t`).

---

## Bug 3: Queue item size mismatch — `uint16_t` data stored in a `uint32_t`-sized queue

**Code:**
```c
adcQueue = xQueueCreate(16, sizeof(uint32_t));  // 4-byte items
// ...
uint16_t val = ADC1->DR;                         // 2-byte value
xQueueSend(adcQueue, &val, portMAX_DELAY);        // copies 2 bytes into 4-byte slot
```

**Failure mode:**
The queue was created with 4-byte items (`sizeof(uint32_t)`), but the data being sent is only 2 bytes (`uint16_t`). `xQueueSend` copies `sizeof(uint32_t)` bytes from the address of `val`. This reads 2 bytes of stack garbage beyond `val` into the queue, and when received in `ProcessTask` into a `uint16_t v`, only 2 of the 4 queue bytes are used — the upper bytes are undefined/garbage.

**Fix:**
Either match the queue item size to the data:

```c
adcQueue = xQueueCreate(16, sizeof(uint16_t));
```

Or use a `uint32_t` variable and promote the value:

```c
uint32_t val = ADC1->DR;
xQueueSendFromISR(adcQueue, &val, &xHigherPriorityTaskWoken);
```

---

## Bug 4: `char buf[64]` is too small — buffer overflow via `sprintf`

**Code:**
```c
char buf[64];
sprintf(buf, "ADC=%u total=%lu\r\n", v, sampleCount);
```

**Failure mode:**
The string `"ADC="` (4 chars) + a uint16 value up to 65535 (5 chars) + `" total="` (7 chars) + a uint32 value up to 4,294,967,295 (10 chars) + `"\r\n"` (2 chars) = up to **28 chars**. That fits in 64, so in *normal* operation this is fine. However, `sampleCount` grows unbounded and is never reset. Once `sampleCount` reaches very large values (approaching `UINT32_MAX` = 4,294,967,295, which is 10 digits), the total can still fit. But the **real danger** is that `sprintf` provides no bounds checking — if the format or data ever changes, or if `sampleCount` were larger, it could overflow. More critically, with only 64 bytes of task stack (see Bug 6), the stack frame for `buf[64]` plus local variables plus function call overhead may already be tight.

Actually, re-examining: 64 bytes is adequate for the string itself (~28 bytes max). The main concern here is really Bug 6 (stack size). This is a minor/defensive issue but `snprintf` should be used instead:

**Fix:**
```c
snprintf(buf, sizeof(buf), "ADC=%u total=%lu\r\n", v, sampleCount);
```

---

## Bug 5: Task stack size is far too small — stack overflow

**Code:**
```c
xTaskCreate(ProcessTask, "proc", 64, NULL, 2, NULL);
```

**Failure mode:**
`ProcessTask` allocates `uint16_t v` (2 bytes), `char buf[64]` (64 bytes), plus stack frame for `sprintf` (which on ARM typically uses 40–100+ bytes of stack for internal state), plus stack frame for `SPI_Write`, `strlen`, etc. The total stack usage easily exceeds 200+ bytes. FreeRTOS stack sizes on Cortex-M are specified in **words** (4 bytes each), so 64 words = 256 bytes. With `sprintf`'s internal stack usage plus the 64-byte buffer plus other frame overhead, this is highly likely to cause a **stack overflow**, corrupting adjacent memory, the task control block, or other tasks' stacks.

**Fix:**
Increase the stack size substantially:

```c
xTaskCreate(ProcessTask, "proc", 256, NULL, 2, NULL);  // 256 words = 1024 bytes
```

Or use `configMINIMAL_STACK_SIZE` as a baseline and adjust based on `uxTaskGetStackHighWaterMark`.

---

## Bug 6: No interrupt flag clearing in the ADC ISR

**Code:**
```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    xQueueSend(adcQueue, &val, portMAX_DELAY);
    sampleCount++;
}
```

**Failure mode:**
The ISR reads `ADC1->DR` but never clears the ADC interrupt pending flag (e.g., by writing to the ADC's interrupt clear/status register). On most Cortex-M4 microcontrollers, if the interrupt source is not cleared, the interrupt will **re-fire immediately** after exiting the ISR, causing an infinite interrupt storm. This will lock up the system or starve all tasks.

**Fix:**
Clear the interrupt flag before or after reading the data register:

```c
void ADC_IRQHandler(void) {
    uint16_t val = ADC1->DR;
    ADC1->SR = ~ADC_FLAG_EOC;  // Clear end-of-conversion flag (device-specific)
    // ... rest of ISR
}
```

---

## Bug 7: ADC interrupt priority is too high for FreeRTOS API calls

**Code:**
```c
NVIC_SetPriority(ADC_IRQn, 0);
```

**Failure mode:**
`configMAX_SYSCALL_INTERRUPT_PRIORITY = 5` means that only interrupts with priority **numerically ≥ 5** (lower urgency on Cortex-M) may call FreeRTOS API functions. The ADC interrupt is set to priority **0**, which is higher priority than the maximum syscall priority. Calling `xQueueSend` (or any FreeRTOS API) from an interrupt at priority 0 violates the FreeRTOS interrupt-safety contract. If a task at a higher priority than 5 is running and the ADC ISR preempts it, and the ISR tries to enter a critical section or access scheduler data structures, it can corrupt kernel state.

**Fix:**
Set the ADC interrupt priority to a value ≥ `configMAX_SYSCALL_INTERRUPT_PRIORITY`:

```c
NVIC_SetPriority(ADC_IRQn, 5);  // or higher number, e.g., 5, 6, ...
```

---

## Summary Table

| # | Bug | Severity |
|---|-----|----------|
| 1 | `xQueueSend` used from ISR instead of `xQueueSendFromISR` | **Critical** |
| 2 | `sampleCount++` race condition (no protection) | **High** |
| 3 | Queue item size mismatch (`uint32_t` queue, `uint16_t` data) | **High** |
| 4 | `sprintf` used instead of `snprintf` (defensive) | **Low** |
| 5 | Task stack size (64 words) too small | **Critical** |
| 6 | ADC interrupt flag never cleared → infinite interrupt storm | **Critical** |
| 7 | ADC NVIC priority (0) below `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5) | **Critical** |