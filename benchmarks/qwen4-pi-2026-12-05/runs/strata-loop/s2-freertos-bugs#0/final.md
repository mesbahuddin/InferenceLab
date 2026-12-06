Done. I analyzed the FreeRTOS code and wrote the full bug report to `answer.md`. Found 8 bugs:

1. **IRQ priority 0** is *above* `configMAX_SYSCALL_INTERRUPT_PRIORITY = 5`, making `xQueueSend` from the ISR illegal — the ISR isn't masked during kernel critical sections → data-structure corruption. Fix: priority 5.
2. **`portMAX_DELAY` in an ISR** — ISRs can't block; queue-full hangs/corrupts. Fix: timeout 0, drop sample.
3. **Queue size mismatch** — queue created with `sizeof(uint32_t)` but `uint16_t` sent/received: 4-byte copies through 2-byte stack objects → stack corruption both ways. Fix: all `uint16_t`.
4. **Interrupt flag never cleared** → interrupt storm, system appears hung. Fix: check/clear the ADC status flag.
5. **`sampleCount` not `volatile`** — shared ISR/task, compiler can cache stale value. Fix: `volatile`.
6. **Binary semaphore used as mutex** — no priority inheritance → priority inversion. Fix: `xSemaphoreCreateMutex()`.
7. **Task stack 64 words (256 bytes)** with `buf[64]` + `sprintf` → near-certain stack overflow; creation result also unchecked. Fix: bigger stack, check return, verify high-water mark.
8. **Unchecked NULL handles** from queue/semaphore creation → hard fault on heap exhaustion. Fix: check/assert.