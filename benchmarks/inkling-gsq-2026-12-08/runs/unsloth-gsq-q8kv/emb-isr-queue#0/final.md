Done. The compiler check passes with `-Wall -Wextra` and no warnings.

**What was wrong with the original handler** (`answer.c`, explained in `answer.md`):

1. `xQueueSend()` — a blocking task API — used in an ISR; must be `xQueueSendFromISR()`.
2. `vTaskDelay(1)` — illegal in interrupt context; removed.
3. No `portEND_SWITCHING_ISR(woken)` — the ISR must signal whether a higher-priority task was woken so the scheduler can switch.
4. Reads only one byte — must loop until `RXNE` clears (reading `DR` clears `RXNE`).
5. PE/FE/NE/ORE error flags were never examined; the corrected handler checks them (leaving the error path as a hook, since nothing blocking may run in ISR context).

`answer.c` compiles for the target:
```
C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
```
→ `OK`