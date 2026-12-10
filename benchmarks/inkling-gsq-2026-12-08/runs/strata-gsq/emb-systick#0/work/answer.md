# systick_init

- Core clock: 72 MHz → 1 ms = 72,000 ticks. SysTick LOAD is a reload value of N-1 for N ticks, so LOAD = 72000 - 1 = 71999.
- CTRL: CLKSOURCE (processor clock, bit 2) + TICKINT (interrupt on, bit 1) + ENABLE (bit 0).
- VAL is cleared to start the counter fresh.
