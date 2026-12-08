# SysTick 1 ms tick on STM32F1 @ 72 MHz

## Approach

The SysTick timer is a 24-bit down-counter. It loads `LOAD` when enabled (or
after reaching 0), counts down to 0, then reloads and signals (setting COUNTFLAG
and raising the SysTick exception if TICKINT is set) on that wrap. So the number
of core clocks per interrupt period is `LOAD + 1`.

For a 72 MHz processor clock and a 1 ms period:

- ticks per period = 72,000,000 Hz × 0.001 s = 72,000
- `LOAD = 72000 - 1 = 71999` (fits comfortably in the 24-bit limit of 0x00FFFFFF)

## Register writes

1. `LOAD = 71999` — sets the reload value.
2. `VAL = 0` — clears the current count value, so the first period is a full
   1 ms rather than a partial one.
3. `CTRL = CLKSOURCE | TICKINT | ENABLE` (written in a single store):
   - `CLKSOURCE_Msk` (bit 2): select the processor clock (HCLK/2 is an option,
     but the task requires the processor clock).
   - `TICKINT_Msk` (bit 1): enable the SysTick interrupt.
   - `ENABLE_Msk` (bit 0): start the counter.

`SysTick_Config()` is not used; the registers are programmed directly with the
CMSIS macros provided in `board.h`. The CTRL write is done as one volatile
store, so the counter starts exactly once with all flags configured.

## Verification

Compiles cleanly with:

    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o