Done. Summary:

- **`answer.c`** — `systick_init()` sets `LOAD = 71999` (72 000 cycles per ms at 72 MHz), clears `VAL`, and enables `CLKSOURCE` (core clock), `TICKINT`, and `ENABLE` in `CTRL`. No `SysTick_Config()` call; only the provided CMSIS definitions are used.
- **`answer.md`** — explanation of the LOAD arithmetic and CTRL bits.
- Verified: compiles cleanly for cortex-m4 with `-Wall -Wextra`.