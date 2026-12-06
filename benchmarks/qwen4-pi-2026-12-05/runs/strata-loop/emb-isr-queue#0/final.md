Done. The task is complete:

**Problems found in the original handler** (`answer.md` for details):
1. `xQueueSend()` — a blocking, task-level API — is called from an ISR with `portMAX_DELAY`, which can hang the whole system if the queue fills. Must use `xQueueSendFromISR()`.
2. `vTaskDelay(1)` in an ISR is illegal — interrupts can't sleep/block; it stalls the interrupt and other ISRs.
3. No `portYIELD_FROM_ISR()` after sending to a queue, so a woken higher-priority task isn't scheduled promptly.
4. No overrun (ORE) handling, which can cause repeated RXNE interrupts.

**Deliverables** (compiled cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -Wall -Wextra`):
- `answer.c` — corrected handler using `xQueueSendFromISR` with a woken flag, `portYIELD_FROM_ISR()` on exit, DR read (clears RXNE/ORE), and an explicit ORE clear.
- `answer.md` — explanation of each bug.