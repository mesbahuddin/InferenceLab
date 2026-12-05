# systick_init for 1 ms tick on STM32F1 @ 72 MHz

With CLKSOURCE set, SysTick is clocked from the core clock (72 MHz).
The counter counts down from LOAD to 0 (LOAD + 1 cycles) and then wraps,
so for a 1 ms period:

    LOAD = (72,000,000 / 1,000) - 1 = 71,999

Steps in `answer.c`:
1. `SysTick->LOAD = 72000 - 1` — sets the 1 ms reload value.
2. `SysTick->VAL = 0` — clears the current value (a write clears it).
3. `SysTick->CTRL = CLKSOURCE | TICKINT | ENABLE` — select processor clock,
   enable the SysTick interrupt, and start the counter.

The first interrupt fires after the full reload period (~1 ms).