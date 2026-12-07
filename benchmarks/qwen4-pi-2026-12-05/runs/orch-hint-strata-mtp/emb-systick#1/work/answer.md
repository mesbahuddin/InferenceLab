# SysTick 1 ms on a 72 MHz STM32F1

## Goal
Make the SysTick timer raise an interrupt every 1 ms, using the processor
(core) clock as its time base.

## Register values

### `SysTick->LOAD = 72000 - 1 = 71999`
The core clock is 72 MHz, i.e. 72,000,000 cycles per second.
One millisecond is 1/1000 s, so the number of core cycles per 1 ms is:

    72,000,000 cycles/s * 0.001 s = 72,000 cycles

SysTick is a **down counter** that counts from `LOAD` down to 0 and then
wraps back to `LOAD`. Because 0 is one of the counted states, the counter
visits `LOAD+1` distinct values (LOAD, LOAD-1, ..., 1, 0) before the wrap.
To get exactly 72,000 ticks per period the reload value must be one less
than the desired count:

    LOAD = 72000 - 1 = 71999

71999 (0x11997) fits within the 24-bit SysTick reload range (max 0xFFFFFF),
so no prescaler issues arise.

### `SysTick->VAL = 0`
Clearing the current value resets the countdown so the first interrupt
timing is deterministic (it also clears any pending count-to-zero status).

### `SysTick->CTRL`
Three bits are OR'd together:

| Bit / macro                    | Value | Meaning |
|--------------------------------|-------|---------|
| `SysTick_CTRL_CLKSOURCE_Msk`   | 1<<2  | Select the **processor clock** (not the external reference clock) as the SysTick clock source. |
| `SysTick_CTRL_TICKINT_Msk`     | 1<<1  | Enable the SysTick exception / interrupt on count-to-zero. |
| `SysTick_CTRL_ENABLE_Msk`      | 1<<0  | Start (enable) the counter. |

`CTRL` is written with a single assignment after `LOAD` and `VAL`, so the
counter starts fresh with the reload value already programmed.

## Notes
- `SysTick_Config()` is **not** used, per the task; the registers are
  programmed directly.
- Only the CMSIS definitions provided in `include/board.h` are used.