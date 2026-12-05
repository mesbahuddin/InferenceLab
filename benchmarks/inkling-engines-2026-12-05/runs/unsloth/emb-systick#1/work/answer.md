# systick_init

- 72 MHz core clock, 1 ms period => 72,000 clock cycles per interrupt.
- `SysTick->LOAD = 72000 - 1` (the counter loads this value on each reload, so the period is LOAD + 1 clocks).
- `SysTick->VAL = 0` clears the current counter.
- CTRL: CLKSOURCE=1 (processor clock), TICKINT=1 (interrupt on each reload), ENABLE=1 (start counting).
- Flags are OR'd into CTRL, so no pre-existing bits are required to be zero.
