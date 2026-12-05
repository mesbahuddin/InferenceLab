<thinking>
We need to write systick_init for STM32F1 at 72 MHz, SysTick using processor clock, 1 ms interrupt. Reload value = 72000 - 1 = 71999. Enable CLSOURCE (processor clock), TICKINT, ENABLE. Also clear VAL (writing LOAD clears VAL in ARM). Provide code with comments.

Note that STM32F1 needs NVIC enable for SysTick IRQ — but the user said use only these CMSIS definitions. The NVIC enable would require NVIC definitions (NVIC_EnableIRQ or writing to 0xE000E100). Since only those definitions are allowed, I'll mention that SysTick interrupt at the core level is enabled; NVIC enable requires ISER[1] bit 12 (SysTick IRQ #15). But instructions say use only those definitions. I'll provide code that sets TICKINT and note the caveat, maybe include optional NVIC write via direct register pointer? That would introduce new definitions. Better: strictly comply, and add a note in prose about NVIC enabling (IRQ 15 in ISER[1]) outside the code block.

Let me write:

```c
void systick_init(void)
{
    /* Processor clock = 72 MHz -> 72000 ticks per millisecond.
       LOAD is decremented to 0, so reload with (ticks - 1). */
    SysTick->LOAD = 72000UL - 1UL;   /* = 71999 */
    SysTick->VAL  = 0UL;             /* clear current value / any pending count */

    /* CTRL: CLSOURCE = 1 (processor clock, not reference clock),
            TICKINT = 1 (assert SysTick exception on count-to-zero),
            ENABLE  = 1 (start the counter) */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Order: writing VAL before CTRL enable is fine; also writing CTRL enables. Actually clearing VAL: writing any value clears it. Fine.

Note CALIB unused (only relevant for reference clock 10ms calibration; not needed).

Add note about CALIB: could assert. Keep it simple.

Also mention SysTick_Handler must be defined; and NVIC enable.

I'll produce the code block plus brief notes.
</thinking>

```c
void systick_init(void)
{
    /* 72 MHz core clock -> 72 000 processor-clock ticks per millisecond.
       The SysTick counter counts LOAD, LOAD-1, ... , 1, 0 and then wraps,
       i.e. LOAD+1 ticks per period, so load (ticks - 1). */
    SysTick->LOAD = 72000UL - 1UL;   /* 71999 */

    /* Writing any value clears the current down-counter (and any pending
       count-down state). Do this before enabling so the first period is a
       full 1 ms. */
    SysTick->VAL = 0UL;

    /* CTRL:
         CLSOURCE = 1  -> use the processor clock (FCLK = 72 MHz), not the
                          external reference clock
         TICKINT  = 1  -> raise the SysTick exception on count-down to 0
         ENABLE   = 1  -> start the counter
       CALIB is deliberately unused: it only describes the reload value that
       gives exactly 10 ms with the external reference clock, which we are not
       using. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Notes (outside the requested function):

- The core-level request is enabled by `TICKINT`, but on the Cortex-M3 core the SysTick exception (#15) must also be unmasked in the NVIC (`ISER[1]` bit 15-8 = 7, i.e. bit 15 of `NVIC_ISER`) before the handler runs. That needs NVIC definitions, which you said not to use, so add `NVIC_EnableIRQ(SysTick_IRQn)` or an equivalent write in your own code if you want the ISR to fire.
- You must provide the handler, e.g. `void SysTick_Handler(void) { ... }`, and keep it short — it runs every 1 ms.
- If your system clock is not actually 72 MHz (e.g. an 8 MHz HSE with a different PLL multiplier), change `72000UL - 1UL` to `SystemCoreClock / 1000UL - 1UL` so it tracks the real core frequency.