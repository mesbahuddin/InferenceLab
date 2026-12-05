```c
void systick_init(void)
{
    SysTick->LOAD = (72000U - 1U);          /* 72 MHz / 1000 = 72000 ticks per 1 ms, LOAD is N-1 */
    SysTick->VAL  = 0U;                     /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* clock source = processor clock (HCLK) */
                  | SysTick_CTRL_TICKINT_Msk     /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;     /* enable counter */
}
```

**How it works:**

- **`LOAD = 72000 - 1`** — The core clock runs at 72 MHz, so one millisecond contains 72 000 clock cycles. The SysTick reload register is the *maximum* count value (it counts down from LOAD to 0 inclusive, i.e. LOAD + 1 ticks), so we write 71999.
- **`VAL = 0`** — Clears the current down-counter so the first period is a full millisecond.
- **`CTRL`** — Three bits ORed together:
  - `CLKSOURCE` selects the processor clock (not the external reference).
  - `TICKINT` enables the SysTick exception so the CPU is interrupted on underflow.
  - `ENABLE` starts the counter.

Every 72 000 core-clock cycles the counter reaches zero, reloads from `LOAD`, and fires the SysTick interrupt — giving a precise 1 ms period.