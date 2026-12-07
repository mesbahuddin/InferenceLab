# SysTick 1 ms init on STM32F1 @ 72 MHz

## Reload value

The core (processor) clock is 72 MHz, so one period of 1 ms is
72,000,000 / 1,000 = 72,000 clock cycles.

SysTick is a **down counter** that counts LOAD, LOAD−1, … , 1, 0 and then
wraps — i.e. it performs **LOAD + 1** cycles per period. To get exactly
72,000 cycles, the reload value must be:

```
LOAD = 72,000 − 1 = 71999
```

(The common off-by-one: writing 72,000 would give a 72,001-cycle ≈ 1.000014 ms period.)

Setting `CTRL.CLKSOURCE = 1` selects the **processor clock** (FCLK), not the
external reference which on this part is HCLK/8 — essential for getting the
full 72 MHz (with the ref-clock option the tick would be 9 MHz and the period 8× too long).

## Register write order

1. **Disable** (`CTRL &= ~ENABLE`): ensures the counter never runs with an
   invalid reload/source configuration while we reprogram it.
2. **Clear the current value** (`VAL = 0`): writing any value to VAL loads it
   into the down counter and clears the COUNTFLAG. Clearing to 0 also guarantees
   the counter is reloaded from LOAD on its next down-count, so the *first*
   interrupt comes a full 1 ms after enabling — no stale/partial counter value.
3. **Set `LOAD = 71999`** while still disabled.
4. **Enable everything in one CTRL write**: `CLKSOURCE | TICKINT | ENABLE`.
   The counter starts counting immediately from LOAD, the interrupt fires when
   it reaches 0 (after exactly 72,000 cycles = 1 ms), then it reloads and fires
   every 1 ms thereafter. Doing this in a single store avoids any window where
   the timer is enabled but not yet fully configured.