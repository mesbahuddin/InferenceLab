# SysTick 1 ms init (STM32F1, 72 MHz)

`systick_init()` in `answer.c`:

1. **LOAD = 71999** — SysTick is a down-counter that fires when it reaches 0,
   then reloads, so the period is `LOAD + 1` ticks. At 72 MHz, 1 ms = 72,000
   core cycles, so `LOAD = 72000 - 1 = 71999` (well within the 24-bit field).
2. **VAL = 0** — clear the current value so the first period is exactly 1 ms.
3. **CTRL = CLKSOURCE | TICKINT | ENABLE** — one write that:
   - selects the **processor clock** (CLKSOURCE=1; on the F1 this is the core
     clock, 72 MHz, not the external 9 MHz reference),
   - enables the SysTick exception (TICKINT) so the ISR fires each period,
   - starts the counter (ENABLE).

`SysTick_Config()` is not used; registers are written directly via the CMSIS
definitions. The NVIC enable for SysTick (IRQ 15) is assumed to be handled by
the platform/startup code, consistent with the provided stand-in header.