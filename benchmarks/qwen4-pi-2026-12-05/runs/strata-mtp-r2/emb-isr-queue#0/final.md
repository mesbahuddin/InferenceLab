Done. The task is complete:

**Deliverables** (in `F:/InferenceLab/benchmarks/qwen4-pi-2026-12-05/runs/strata-mtp-r2/emb-isr-queue#0/work`):
- `answer.c` — corrected USART2 ISR, compiles cleanly with `arm-none-eabi-gcc -Wall -Wextra` (no warnings)
- `answer.md` — explanation of the bugs

**Bugs found in the original handler:**
1. **`xQueueSend()` in an ISR** — the task-level blocking API must never be called from interrupt context; replaced with `xQueueSendFromISR()` (which also can't deadlock on a full queue with `portMAX_DELAY`).
2. **`vTaskDelay(1)` in an ISR** — illegal and pointless; an ISR must return immediately. Replaced with `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to let a task unblocked by the send run right away.
3. **No flag-clearing/overrun awareness** — RXNE is cleared by the SR-read → DR-read sequence, which also clears ORE; the corrected code makes this explicit and drains DR even on overrun so reception recovers.
4. **Missing yield request** — without `portYIELD_FROM_ISR`, an unblocked higher-priority task waits for the next SysTick.