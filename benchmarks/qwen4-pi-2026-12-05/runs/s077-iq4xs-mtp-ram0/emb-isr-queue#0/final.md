Done. The original handler has four bugs:

1. **`xQueueSend` in an ISR** — must use `xQueueSendFromISR` (never blocks, takes a "task woken" flag).
2. **`portMAX_DELAY` in an ISR** — infinite blocking wait in interrupt context; would hang the system when the queue fills. The FromISR variant simply fails and the byte is dropped.
3. **`vTaskDelay(1)` in an ISR** — sleeping/delaying is illegal in interrupt context. The correct alternative is `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` to let a newly-woken higher-priority task run.
4. **No error handling** — ORE/FE/NE/PE flags aren't checked; the byte in `DR` is corrupt when they're set. The fix reads `SR` once, reads `DR` (this SR→DR sequence clears RXNE and ORE), and discards the byte on error.

Deliverables in the work folder:
- `answer.c` — corrected handler starting with `#include "board.h"`; verified it compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude` (no warnings).
- `answer.md` — explanation of the bugs and the fix.