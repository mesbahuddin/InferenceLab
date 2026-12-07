Done. The task is complete:

- **`answer.c`** — `systick_init()` sets `LOAD = 71999` (72,000 cycles = 1 ms at 72 MHz), clears `VAL`, and enables CLKSOURCE (processor clock), TICKINT, and ENABLE in `CTRL`. No `SysTick_Config()`.
- **`answer.md`** — explanation of the setup.

It compiles cleanly for the Cortex-M4 target with `-Wall -Wextra` (verified with the provided command → `BUILD_OK`).