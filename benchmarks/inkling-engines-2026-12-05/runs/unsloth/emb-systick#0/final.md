Done. `answer.c` sets up SysTick for a 1 ms interrupt at 72 MHz:

- `LOAD = 72,000 − 1 = 71,999` (down-counter; 24-bit max is fine)
- `VAL = 0` to clear the current count
- `CTRL = CLKSOURCE | TICKINT | ENABLE` (processor clock source, interrupt on wrap, enabled)

Compiles cleanly with the given arm-none-eabi-gcc invocation. Brief rationale in `answer.md`.