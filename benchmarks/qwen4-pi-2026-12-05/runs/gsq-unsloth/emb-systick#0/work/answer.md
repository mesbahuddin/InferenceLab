# Explanation

The SysTick timer counts down from `LOAD` to 0 and then reloads, generating an interrupt
when `TICKINT` is enabled. It interrupts every `LOAD + 1` clock cycles.

At a 72 MHz core clock, 1 ms = 72000 cycles, so:

- **CTRL** = `CLKSOURCE | TICKINT | ENABLE`
  - `CLKSOURCE` selects the processor (core) clock instead of the external reference clock.
  - `TICKINT` enables the interrupt on counter underflow.
  - `ENABLE` starts the counter.
- **LOAD** = 72000 − 1 = 71999, giving a period of exactly 1 ms.
- **VAL** = 0 so the counter starts fresh from the reload value.

`SysTick_Config()` is not used; the registers are programmed directly with the provided CMSIS definitions.