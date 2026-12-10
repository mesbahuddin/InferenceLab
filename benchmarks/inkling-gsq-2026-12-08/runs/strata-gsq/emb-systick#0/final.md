Done. `answer.c` compiles cleanly with the given arm-none-eabi-gcc (no warnings).

- 72 MHz → 1 ms = 72,000 ticks; SysTick `LOAD` is 0-based, so `LOAD = 72000 - 1 = 71999`.
- `CTRL = CLKSOURCE | TICKINT | ENABLE` — tick from the processor clock with the interrupt enabled.
- Short explanation also in `answer.md`.