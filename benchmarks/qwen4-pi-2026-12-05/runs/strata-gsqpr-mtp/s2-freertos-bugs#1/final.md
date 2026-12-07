Done. I analyzed the FreeRTOS code and wrote the full bug report to `answer.md` in the working folder.

**Bugs found (7 major + minor issues):**

1. **ISR uses task-level `xQueueSend` with `portMAX_DELAY`** — illegal from interrupt context; corrupts kernel lists. Fix: `xQueueSendFromISR(..., &woken)` + `portYIELD_FROM_ISR(woken)`.
2. **ADC IRQ priority 0, below `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`** — this ISR preempts critical sections and may not legally call any FreeRTOS API. Fix: `NVIC_SetPriority(ADC_IRQn, 5)` while disabled, then enable.
3. **Queue item-size mismatch** — queue created with `sizeof(uint32_t)` but a 2-byte `uint16_t` is sent; receive copies 4 bytes into a 2-byte variable → garbage data + stack corruption. Fix: `xQueueCreate(16, sizeof(uint16_t))`.
4. **`xSemaphoreCreateBinary()` starts unavailable** — the first `xSemaphoreTake(spiLock, portMAX_DELAY)` blocks forever. Fix: `xSemaphoreGive` after creation, or use a mutex (also fixes priority inversion).
5. **Unprotected shared `sampleCount`** — non-atomic RMW race between ISR and task. Fix: `volatile` + `taskENTER_CRITICAL` around both accesses (only valid after fix #2).
6. **Task stack = 64 words** with `char buf[64]` + `sprintf` — guaranteed stack overflow. Fix: ~256+ words and `snprintf`.
7. **Task priority 2** may map to an NVIC priority above the syscall threshold, making its API calls unsafe. Fix: lower the task priority within the safe range.

Minor: `%lu` vs `uint32_t` cast, unchecked creation return values, silent queue-overflow drops.