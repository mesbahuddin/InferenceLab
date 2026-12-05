# systick_init

- Core clock: 72 MHz (72,000,000 Hz). SysTick counts at the processor clock with the
  external clock source (its own CLKSOURCE bit), so 1 ms = 72,000 ticks.
- `LOAD` is a 24-bit down-counter that counts from LOAD down to 0, so reload value =
  72,000 - 1 = 71,999.
- Write `VAL = 0` to clear the current count, then set CTRL to enable the tick interrupt
  and keep the external (processor) clock source selected.

The code compiles cleanly with `-Wall -Wextra` for `cortex-m4`/`thumb`.
