Done — wrote `answer.md` with the full bug report. Found bugs:

1. **ISR priority 0 < `configMAX_SYSCALL_INTERRUPT_PRIORITY` (5)** — FreeRTOS can't mask the ISR, so kernel data structures get corrupted by a preemptive `xQueueSend`. Fix: priority 5.
2. **`portMAX_DELAY` + plain `xQueueSend` inside an ISR** — ISRs must never block; must use `xQueueSendFromISR` with `portYIELD_FROM_ISR`. Hangs/asserts when the 16-deep queue fills.
3. **Queue item size mismatch** — queue created with `sizeof(uint32_t)` but sends a `uint16_t`, so it copies 4 bytes from a 2-byte object (stack over-read, garbage upper half).
4. **Shared `sampleCount` not `volatile`, no protection** — race between ISR increment and task read; compiler may cache it. Fix: `volatile` + critical section around the read.
5. **Task stack 64 words** with a 64-byte buffer + `sprintf` + `SPI_Write` — certain stack overflow. Fix: ~512 words and `snprintf`.
6. **ADC interrupt flag never cleared** — the ISR re-fires forever, starving the scheduler.
7. **No NULL/assert checks** on `xSemaphoreCreateBinary` / `xQueueCreate` / `xTaskCreate`.

Plus minor notes (`%lu` cast, mutex vs binary semaphore, dead `for(;;)` after `vTaskStartScheduler`).