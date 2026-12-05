# systick_init explanation

With a 72 MHz core clock, a 1 ms tick period needs 72,000 clock cycles.
SysTick counts down from LOAD to 0 and then reloads, so LOAD = 72000 - 1 = 71999.

- `SysTick->LOAD = 72000 - 1` sets the 1 ms period (24-bit register; 71999 fits).
- `SysTick->VAL = 0` clears the current value so the first period is also a full 1 ms.
- `SysTick->CTRL` is written once with:
  - `CLKSOURCE` (bit 2): select the processor clock (72 MHz), not the external reference clock.
  - `TICKINT` (bit 1): enable the SysTick interrupt on wrap.
  - `ENABLE` (bit 0): start the counter.

The CTRL write is done last, in a single store, so the timer starts already configured
to interrupt using the processor clock. SysTick_Config() is not used.