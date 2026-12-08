Done. Deliverables in this folder:

- **`answer.c`** — corrected handler, starts with `#include "board.h"`, compiles cleanly for Cortex-M4 with the given command (verified, `BUILD_OK`, no warnings).
- **`answer.md`** — explanation.

**Bugs found in the original ISR:**
1. `xQueueSend(..., portMAX_DELAY)` — a blocking call is illegal in an ISR; replaced with `xQueueSendFromISR()`.
2. `vTaskDelay(1)` — cannot be called from an ISR (no task context; would hang/corrupt the scheduler); removed.
3. The ISR-safe send's "higher-priority task woken" flag was ignored; the handler now calls `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` at exit so a context switch happens immediately if a waiting task was unblocked.
4. The flag-clearing mechanism (read `SR` then `DR`) was actually correct for RXNE on STM32; noted in the explanation that ORE handling could optionally drop the stale overrun byte.