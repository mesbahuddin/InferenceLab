Done. Files in `F:/InferenceLab/benchmarks/qwen4-pi-2026-12-05/runs/strata-loop/emb-isr-queue#1/work`:

- **`answer.c`** — corrected `USART2_IRQHandler` (starts with `#include "board.h"`), compiles clean for `cortex-m4` with `-Wall -Wextra`.
- **`answer.md`** — explanation of each defect.

**What was wrong:**

1. **`xQueueSend(..., portMAX_DELAY)` in an ISR** — a blocking call in interrupt context; the ISR can't park, gets no ticks, and nothing can drain the queue while it waits → deadlock on the first full queue. Must be `xQueueSendFromISR()`, never blocking.
2. **`vTaskDelay(1)` in an ISR** — illegal/meaningless (scheduler isn't running), and throttles throughput to 1 byte/tick. Pacing belongs in the consumer task.
3. **No `portYIELD_FROM_ISR()`** — a higher-priority task unblocked by the send would run late.
4. **Error flags (ORE/FE/NE/PE) ignored** — a sticky ORE with RXNEIE gives an interrupt storm and lost data; FE/NE/PE bytes are garbage yet were queued anyway.
5. **Flag-clear discipline** — `SR` snapshotted once, `DR` read exactly once (clears RXNE+ORE), and no `DR` read when the interrupt came from another source (TXE/TC/IDLE), so no byte is swallowed.

Corrected flow: snapshot `SR` → bail out if nothing of mine is set → single `DR` read → discard+count on error, otherwise `xQueueSendFromISR()` (count drop if queue full) → `portYIELD_FROM_ISR()`.