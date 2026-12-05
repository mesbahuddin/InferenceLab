```c
void systick_init(void)
{
    SysTick->LOAD = (72000UL - 1UL);          /* 72 MHz / 1000 = 72000 ticks per 1 ms */
    SysTick->VAL  = 0UL;                      /* clear current value */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* use processor clock */
                  | SysTick_CTRL_TICKINT_Msk    /* enable SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;    /* enable counter */
}
```

**Key points:**

- **`LOAD = 72000 - 1`** — The SysTick counter is *downward*-counting and fires when it reaches 0, then reloads. The total number of ticks per period is `LOAD + 1`, so we set `LOAD` to `72000 - 1 = 71999` to get exactly 72 000 ticks.
- **`CLKSOURCE_Msk`** — Selects the processor clock (72 MHz) rather than the external reference clock.
- **`TICKINT_Msk`** — Enables the SysTick exception (IRQ), so `SysTick_Handler` is called every 1 ms.
- **`ENABLE_Msk`** — Starts the counter immediately.
- **`VAL = 0`** — Clears the current value before enabling, ensuring the first interrupt occurs after a full 1 ms period.