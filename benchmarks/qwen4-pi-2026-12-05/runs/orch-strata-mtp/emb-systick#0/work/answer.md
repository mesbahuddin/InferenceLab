# SysTick 1 ms configuration

The SysTick timer counts **down** from the value in `LOAD` to 0, then wraps
back to `LOAD`. Because it counts `LOAD, LOAD-1, ..., 1, 0`, the number of
cycles per period is `LOAD + 1`.

- Target frequency: 1 kHz (1 ms period) from a 72 MHz processor clock.
- Cycles per period = 72 MHz / 1 kHz = 72000.
- Therefore `LOAD = 72000 - 1 = 71999`, which fits in the 24-bit reload register.

Before enabling the counter, `VAL` is cleared to 0. Writing to `VAL` also
clears the COUNTFLAG, and it guarantees the first period is a full
`LOAD + 1` cycles rather than a short partial count.

Control register (`CTRL`) bits:

- `CLKSOURCE = 1` selects the processor clock (HCLK), not the HCLK/8 option,
  giving the full 72 MHz timing assumed above.
- `TICKINT = 1` enables the SysTick exception so the interrupt fires each period.
- `ENABLE = 1` starts the counter.

`SysTick_Config()` is intentionally not used here; the registers are written
directly.