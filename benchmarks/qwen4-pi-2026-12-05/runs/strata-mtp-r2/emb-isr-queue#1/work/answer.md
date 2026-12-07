# What's wrong with the handler

1. **`xQueueSend()` in an ISR** — it is the blocking API; from an ISR you must
   use `xQueueSendFromISR()` (with a ` BaseType_t *woken` out-parameter).
2. **`vTaskDelay(1)` in an ISR** — task delays must never be called from
   interrupt context (they assume task context and block). It also had no
   useful function here.
3. **No deferred context switch** — if `xQueueSendFromISR` unblocks a
   higher-priority task, the ISR must call
   `portYIELD_FROM_ISR(xHigherPriorityTaskWoken)` so the woken task runs
   immediately at ISR exit instead of waiting for the next SysTick.
4. **Error flags unhandled** — with ORE set, RXNE stays asserted and the
   interrupt re-fires forever (interrupt storm) while bytes are lost. The
   fix is to check ORE/PE/FE/NE after seeing RXNE and discard the bad byte;
   the SR-read-then-DR-read sequence clears all of these flags (and RXNE).

Reading `SR` once into a local and then reading `DR` both clears RXNE and any
pending error flags, so the flag is never left set.

The corrected handler is in `answer.c`; it compiles cleanly for
Cortex-M4 with `-Wall -Wextra`.