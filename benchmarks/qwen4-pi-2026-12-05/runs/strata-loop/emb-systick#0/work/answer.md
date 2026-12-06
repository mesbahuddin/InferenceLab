# SysTick 1 ms tick at 72 MHz

SysTick is a 24-bit down counter loaded from `LOAD` and decremented every
processor clock cycle (when `CLKSOURCE` selects the core clock). It sets the
COUNTFLAG and raises the exception when it reaches 0, then reloads — so the
period is `LOAD + 1` cycles.

- Core clock: 72 MHz → 72 000 cycles per millisecond.
- `LOAD = 72000 - 1 = 71999` → interrupt every 72 000 cycles = 1 ms.
- `CTRL` bits:
  - `CLKSOURCE_Msk` (bit 2): select the processor clock (72 MHz) rather than
    the external reference clock (which would be 72/8 = 9 MHz → ~8 ms ticks).
  - `TICKINT_Msk` (bit 1): enable the SysTick exception (the ISR must be
    implemented, e.g. `SysTick_Handler`).
  - `ENABLE_Msk` (bit 0): start the counter.

`VAL = 0` clears any pending count so the first period is exactly 1 ms. The
value 71999 fits comfortably in the 24-bit LOAD register (max 0xFFFFFF =
16 777 215), so a 1 ms tick from a 72 MHz clock is directly supported.