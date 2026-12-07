# SysTick 1 ms init for STM32F1 @ 72 MHz

- The SysTick counter counts **down** and interrupts when it reaches 0, then
  reloads `LOAD`. So for exactly 1 ms at 72 MHz we need 72000 cycles, which
  means `LOAD = 72000 - 1 = 71999` (the counter visits 71999 down to 0, i.e.
  72000 ticks).
- `VAL = 0` clears the current value so the first period is a full 1 ms.
- `CTRL` is written once with:
  - `CLKSOURCE_Msk` (bit 2) → use the processor clock (72 MHz), not the
    external reference clock (which would be 9 MHz on the F1 and give a
    8 ms period).
  - `TICKINT_Msk` (bit 1) → enable the SysTick interrupt.
  - `ENABLE_Msk` (bit 0) → start the counter.

A single write to `CTRL` avoids any window where the timer could run with a
stale configuration. `SysTick_Config()` is not used, per the task.