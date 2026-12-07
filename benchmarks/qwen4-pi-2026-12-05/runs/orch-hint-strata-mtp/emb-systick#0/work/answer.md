# SysTick reload value

With the core clock at 72 MHz and a 1 ms interrupt period, the timer must
count 72,000 clock ticks per millisecond:

    72,000,000 Hz / 1,000 Hz = 72,000 ticks

SysTick counts down from LOAD to 0 and takes 72,000 ticks when LOAD = 71,999
(the reload value is one less than the tick count, since it wraps after 0).
So LOAD = (72,000,000 / 1,000) - 1 = 71,999.

Programming order:
1. LOAD = 71999 — set the period first.
2. VAL = 0 — clear the current value so the first interrupt comes a full
   1 ms later (any write to VAL clears it).
3. CTRL = CLKSOURCE | TICKINT | ENABLE — select the processor clock,
   enable the SysTick interrupt, then enable the counter.