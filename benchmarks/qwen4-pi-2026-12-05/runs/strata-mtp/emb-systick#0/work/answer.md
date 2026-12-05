# SysTick 1 ms init for STM32F1 @ 72 MHz

SysTick on Cortex-M counts down from the value in `LOAD` to 0 and then
reloads. Each tick is one clock period when `CLKSOURCE` is set to the
processor clock (HCLK). At 72 MHz, one period is 1/72 µs, so a 1 ms period
needs 72000 ticks, i.e. `LOAD = 72000 - 1 = 71999` (the counter visits 71999
down to 0, which is 72000 ticks per period).

Sequence:

1. `LOAD = 72000 - 1` — set the reload value.
2. `VAL = 0` — clear the current value so the first period starts fresh.
3. `CTRL = CLKSOURCE | TICKINT | ENABLE` — select the processor clock,
   enable the SysTick exception (IRQ), and start the counter. Setting
   ENABLE last means the interrupt is already armed when counting starts.

`SysTick_Config()` is not used; only the register writes above are performed.