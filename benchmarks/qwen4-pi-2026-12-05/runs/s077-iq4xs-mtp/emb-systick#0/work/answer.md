# Explanation

The SysTick timer counts down from `LOAD` to 0 (72000 ticks for LOAD = 71999), then reloads and asserts its interrupt.

- **Clock source:** Setting `CTRL_CLKSOURCE_Msk` selects the processor clock (HCLK, 72 MHz), not the external reference.
- **Reload value:** 72 MHz → 72000 cycles per ms, so `LOAD = 72000 - 1`. The counter runs through values 71999…0, which is exactly 72000 ticks = 1 ms.
- **Order:** `LOAD` and `VAL` are written before enabling `CTRL` so the counter starts cleanly from 0 with the correct reload value.
- **CTRL** enables both the interrupt (`TICKINT`) and the counter (`ENABLE`) in a single write, which also clears VAL per the ARM Cortex-M reference manual.

No call to `SysTick_Config()` is used.