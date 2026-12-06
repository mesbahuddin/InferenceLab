# SysTick 1 ms initialization (STM32F1 @ 72 MHz)

- **Period calculation:** The SysTick counter decrements from `LOAD` down to 0,
  so it takes `LOAD + 1` core clock cycles per period. For a 1 ms period at
  72 MHz: `72,000,000 / 1,000 = 72,000` ticks, hence `LOAD = 72000 - 1 = 71999`.
- **VAL = 0:** Clears the current value so the first period is a full 1 ms
  (the write also triggers a register read that forces the counter to reload).
- **CTRL** is set with:
  - `CLKSOURCE_Msk` — select the processor clock (core clock, 72 MHz) instead
    of the external reference clock.
  - `TICKINT_Msk` — enable the SysTick exception so the CPU is interrupted
    (handler `SysTick_Handler`) every period.
  - `ENABLE_Msk` — start the counter (done last so it starts counting
    immediately with interrupt enabled).

`SysTick_Config()` is not used; the registers are programmed directly.