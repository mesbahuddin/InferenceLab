```c
void systick_init(void)
{
    SysTick->LOAD = 72000UL - 1UL;   /* 72 MHz / 1000 Hz − 1 */
    SysTick->VAL  = 0UL;             /* clear current value   */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* processor clock */
                  | SysTick_CTRL_TICKINT_Msk     /* enable interrupt  */
                  | SysTick_CTRL_ENABLE_Msk;     /* enable counter    */
}
```

**How it works:**

- **`LOAD = 71999`** — The reload value. At 72 MHz the timer counts down from 71 999 to 0, which is 72 000 ticks = 1 ms (72 000 / 72 000 000 Hz).
- **`VAL = 0`** — Clears the current-value register so the first period is also exactly 1 ms.
- **`CTRL`** — OR-combines three bits:
  - `CLKSOURCE` (bit 2): selects the processor clock (HCLK / 1) as the SysTick source rather than the external reference.
  - `TICKINT` (bit 1): enables the SysTick exception so the CPU is interrupted on every underflow (count reaches 0).
  - `ENABLE` (bit 0): starts the counter.