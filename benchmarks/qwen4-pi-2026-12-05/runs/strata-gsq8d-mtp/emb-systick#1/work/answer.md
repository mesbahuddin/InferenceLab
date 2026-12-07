# Explanation

The SysTick timer counts **down** from `LOAD` to 0 and asserts an interrupt when it wraps.

- Core clock is 72 MHz, so for a 1 ms period we need 72 000 ticks.
- `LOAD = 72000 - 1 = 71999`: the counter counts 72000 edges (71999 → 0 → wrap) before the exception fires, giving exactly 1 ms.
- `VAL = 0` resets the counter so the first period is a full 1 ms.
- `CTRL` bits:
  - `CLKSOURCE` (bit 2) = 1 selects the processor clock (72 MHz), as required.
  - `TICKINT` (bit 1) enables the SysTick exception.
  - `ENABLE` (bit 0) starts the counter.

The interrupt must be handled by a `SysTick_Handler` somewhere in the project (not part of this task).