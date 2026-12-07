Done. Created:

- **`answer.c`** — `systick_init(void)` that:
  - Sets `LOAD = 71999` (72000 cycles at 72 MHz; counter counts down through 0, so N-1 gives N ticks)
  - Clears `VAL` for a full first period
  - Writes `CTRL` once with `CLKSOURCE` (processor clock), `TICKINT` (interrupt enabled), and `ENABLE`
- **`answer.md`** — brief explanation of the math and register choices.

Verified compilation with the given arm-none-eabi-gcc command: compiles cleanly with `-Wall -Wextra`, no warnings.