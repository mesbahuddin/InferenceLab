# Solution

At a 72 MHz core clock, 1 ms = 72 000 clock cycles. SysTick counts **down** from
its LOAD value to 0 and then wraps, so loading `72000 - 1 = 71999` produces an
interrupt exactly every 72 000 ticks = 1 ms. 71999 fits in the 24-bit LOAD
register (max 0x00FFFFFF).

Order of operations in `systick_init`:

1. `SysTick->LOAD = 71999` — sets the period.
2. `SysTick->VAL = 0` — clears the down-counter so the first period is a full 1 ms.
3. `SysTick->CTRL = CLKSOURCE | TICKINT | ENABLE`:
   - `CLKSOURCE` (bit 2) = 1 selects the processor clock (72 MHz), not the
     external reference clock.
   - `TICKINT` (bit 1) enables the SysTick exception.
   - `ENABLE` (bit 0) starts the counter.

Writing CTRL once with all three bits set enables the timer immediately with the
interrupt and clock source already configured. No `SysTick_Config()` is used.