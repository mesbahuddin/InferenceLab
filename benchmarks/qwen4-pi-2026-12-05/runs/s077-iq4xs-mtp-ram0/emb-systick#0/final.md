Compiles cleanly with `-Wall -Wextra`. 

**answer.c** — `systick_init(void)`:
- `SysTick->LOAD = 72000 - 1` (72 MHz ÷ 1000 = 72000 ticks per ms; LOAD holds value−1 since it counts down 72000→0 = 72000 ticks)
- `SysTick->VAL = 0` to reset the counter
- `SysTick->CTRL` = CLKSOURCE (processor clock) | TICKINT (interrupt enable) | ENABLE

No `SysTick_Config()` used, only the provided CMSIS definitions.