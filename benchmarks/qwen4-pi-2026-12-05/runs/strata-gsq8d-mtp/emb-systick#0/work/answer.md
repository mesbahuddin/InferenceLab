# Explanation

The SysTick timer is a 24-bit down-counter clocked by the processor (core) clock
(`CTRL.CLKSOURCE = 1`, i.e. 72 MHz here). At 72 MHz, 1 ms corresponds to

```
72,000,000 Hz / 1,000 Hz = 72,000 ticks
```

SysTick asserts the interrupt when the counter reloads (goes 0 -> LOAD). The
counter counts LOAD, LOAD-1, ..., 0 — that is **LOAD + 1** ticks — so the reload
value must be `72000 - 1 = 71999`. (71999 fits comfortably in the 24-bit LOAD
register, whose max is 0xFFFFFF = 16,777,215.)

`SysTick->VAL = 0` clears the current count before enabling so the first period
is exactly 1 ms. Finally CTRL is written with all three bits set:

- `CLKSOURCE_Msk` — use the processor/core clock (72 MHz), not the external reference
- `TICKINT_Msk`   — enable the SysTick exception (IRQ)
- `ENABLE_Msk`    — start the counter

The order matters: LOAD and VAL are programmed first, and ENABLE is set last (in
the same CTRL write) so the counter starts cleanly. `SysTick_Config()` is not
used, per the task.