Done. `answer.c` compiles cleanly with the given toolchain.

**Key points:**
- 72 MHz ÷ 1 kHz = 72,000 ticks per ms; `LOAD = 72000 - 1 = 71999`
- `CTRL` set to CLKSOURCE (processor clock) | TICKINT (interrupt each wrap) | ENABLE
- SysTick disabled while configured, then enabled; `VAL` cleared once configured