```c
void systick_init(void)
{
    SysTick->LOAD = (72000U - 1U);                    /* 72 MHz / 1000 Hz − 1 */
    SysTick->VAL  = 0U;                              /* clear current value   */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk      /* processor clock       */
                  | SysTick_CTRL_TICKINT_Msk        /* enable interrupt       */
                  | SysTick_CTRL_ENABLE_Msk;        /* enable counter         */
}
```

**How it works**

- **`LOAD = 72000 − 1`** – The counter reloads with this value and counts down to 0, giving 72 000 ticks per period. At the 72 MHz processor clock that is exactly 1 ms (72 000 / 72 000 000 = 0.001 s). The `−1` accounts for the fact that the counter includes the zero value in its count (N + 1 ticks for a reload value of N).

- **`VAL = 0`** – Resets the current-value register so the first period is a full 1 ms rather than a partial one.

- **`CTRL`** is written last (enabling the timer after LOAD and VAL are set) with three flags OR-ed together:
  - `CLKSOURCE` (bit 2): select the processor clock (HCLK / 1) instead of the external reference clock.
  - `TICKINT` (bit 1): assert the SysTick exception when the counter reaches zero.
  - `ENABLE` (bit 0): start the counter.