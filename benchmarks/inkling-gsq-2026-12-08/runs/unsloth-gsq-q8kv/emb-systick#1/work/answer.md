# SysTick initialization (72 MHz, 1 ms)

`systick_init()` configures SysTick so it raises an interrupt every 1 ms using the processor clock:

- 72 MHz core × 1 ms = 72 000 cycles. SysTick LOAD counts down from the loaded value to 0, so the reload value is `72000 - 1 = 71999`.
- `SysTick_CTRL_CLKSOURCE_Msk` selects the processor clock (bit 2 = 1).
- `SysTick_CTRL_TICKINT_Msk` enables the tick interrupt (bit 1 = 1).
- `SysTick_CTRL_ENABLE_Msk` starts counting (bit 0 = 1).

The sequence disables SysTick first, sets LOAD, clears VAL so counting starts cleanly, then enables it with interrupt and processor-clock source. `SysTick_Config()` is not used.
