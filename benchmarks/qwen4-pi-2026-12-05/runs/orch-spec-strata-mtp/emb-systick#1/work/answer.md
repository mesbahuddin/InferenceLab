# SysTick init — chosen register values

- **CTRL** written twice on purpose:
  - `CTRL = 0` first stops the counter (and clears any stale interrupt state), so it never counts with an old configuration while LOAD/VAL are being set up.
  - Final `CTRL = CLKSOURCE | TICKINT | ENABLE`:
    - `CLKSOURCE_Msk (1<<2)` selects the **processor clock** (72 MHz), not the external divided reference.
    - `TICKINT_Msk (1<<1)` enables the SysTick exception/interrupt.
    - `ENABLE_Msk (1<<0)` starts the counter (written last, so the period starts cleanly).

- **LOAD = (CPU_CLOCK_HZ / TICK_RATE_HZ) - 1 = 71999**: the down-counter counts
  RELOAD, RELOAD-1, ..., 0, i.e. **RELOAD + 1** clock cycles per period before it
  reloads and raises COUNTFLAG. To get exactly 72000 cycles (1 ms at 72 MHz),
  the reload value must be 72000 − 1. This is the classic off-by-one.

- **VAL = 0**: any write clears the down-counter to its reload value, so the
  first interrupt arrives after a **full** 1 ms period rather than a shortened
  remainder of a previous run.

- No magic numbers: `CPU_CLOCK_HZ` (72000000) and `TICK_RATE_HZ` (1000) are
  named macros; the reload is derived from them.