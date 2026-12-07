Done. `answer.c` compiles cleanly with the ARM GCC toolchain (no warnings) for the cortex-m4 target.

Key points of the solution:

- **Reload value:** 72 MHz → 72,000 ticks per ms; since the counter decrements from LOAD down to 0 (LOAD+1 ticks), `LOAD = 72000 - 1 = 71999` (fits in the 24-bit register).
- **VAL = 0** clears the counter so the first interrupt fires exactly 1 ms after enabling.
- **CTRL** written once with `CLKSOURCE_Msk` (processor/core clock), `TICKINT_Msk` (interrupt enabled), and `ENABLE_Msk` (counter started), set last so the timer begins cleanly. No `SysTick_Config()` used.

An explanation is in `answer.md`.