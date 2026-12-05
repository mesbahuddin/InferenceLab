Done. Created `answer.c` with `systick_init()`:

- **LOAD = 71999** (72,000 − 1) → 1 ms period at 72 MHz
- **VAL = 0** to clear the current count
- **CTRL** set in one write with `CLKSOURCE` (processor clock), `TICKINT`, and `ENABLE`

It compiles cleanly with the given arm-none-eabi-gcc command (no warnings). A brief explanation is in `answer.md`.