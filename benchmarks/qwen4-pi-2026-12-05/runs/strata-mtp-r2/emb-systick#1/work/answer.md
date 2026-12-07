# Explanation

With a 72 MHz core clock, a 1 ms tick requires 72,000 clock cycles.

The SysTick counter counts down from LOAD to 0 and wraps, so each period is
LOAD + 1 cycles. Setting `LOAD = 72000 - 1 = 71999` therefore gives exactly
72,000 cycles = 1 ms per interrupt.

Register setup:
- `LOAD = 71999`: reload value for the 1 ms period.
- `VAL = 0`: reset the down-counter so the first period is a full 1 ms.
- `CTRL`:
  - `CLKSOURCE` set (1) → use the processor clock (72 MHz), not the
    external reference clock.
  - `TICKINT` set → raise the SysTick exception on reload so the ISR fires.
  - `ENABLE` set → start the counter.

No `SysTick_Config()` call is used, per the task requirement.