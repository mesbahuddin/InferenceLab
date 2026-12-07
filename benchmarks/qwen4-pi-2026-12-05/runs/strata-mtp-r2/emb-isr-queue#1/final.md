Done. Summary of the bugs and fixes:

**Bugs in the original handler** (in `TASK.md`'s snippet):
1. `xQueueSend()` — a blocking API, illegal in an ISR → replaced with `xQueueSendFromISR()` plus a `BaseType_t *woken` out-parameter.
2. `vTaskDelay(1)` — must never be called from an ISR; removed (it served no purpose).
3. No deferred context switch — added `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` so a woken higher-priority task runs immediately.
4. Overrun/error flags never cleared — with ORE set, RXNE stays asserted and the ISR fires endlessly. The handler now checks `ORE|PE|FE|NE` alongside RXNE and discards corrupted bytes; the SR-read → DR-read sequence clears RXNE and all error flags.

**Deliverables:**
- `answer.c` — corrected handler, starts with `#include "board.h"`
- `answer.md` — explanation

Verified it compiles cleanly for Cortex-M4 with `-mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (no warnings).