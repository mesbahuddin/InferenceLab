# systick_init

- SysTick counts down from `LOAD` and fires its interrupt when `VAL` reaches 0, so for a 1 ms interval at a 72 MHz processor clock: 72,000 ticks per interrupt, i.e. `LOAD = 71999` (fits the 24-bit field).
- `VAL = 0` resets the current count so the timer starts cleanly.
- `CTRL` enables the processor clock source (`CLKSOURCE`), the tick interrupt (`TICKINT`), and the counter itself (`ENABLE`). SysTick_Config() is not used, as required.
