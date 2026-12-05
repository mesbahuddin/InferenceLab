<thinking>
We need to write systick_init for STM32F1 at 72 MHz, SysTick with processor clock, 1 ms interrupt. Reload value = 72000 - 1 = 71999. Enable CLKSOURCE, TICKINT, ENABLE.

Also need NVIC enable for SysTick? The SysTick interrupt is IRQ -1 (SysTick_IRQn). The CMSIS definitions given don't include NVIC. The question says "makes SysTick interrupt every 1 ms" — enabling TICKINT enables the exception request at SysTick peripheral level, but NVIC needs enabling too. However, they say use only these CMSIS definitions. Hmm. I should mention that NVIC needs enabling — perhaps provide optional code with note. But strictly they said use only those definitions. I'll write the function using only those macros, and note that NVIC_EnableIRQ(SysTick_IRQn) plus handler must be enabled elsewhere (e.g., in main or via a note). Maybe I can provide the function cleanly and add a comment/note outside the code block about NVIC.

Let me write:

```c
#include <stdint.h>

#define CPU_CLK_HZ   72000000UL
#define SYSTICK_HZ   1000UL
#define SYSTICK_RELOAD (CPU_CLK_HZ / SYSTICK_HZ - 1UL)

void systick_init(void)
{
    SysTick->LOAD = SYSTICK_RELOAD;   /* 71999 ticks -> 1 ms */
    SysTick->VAL  = 0UL;             /* clear current value, forces reload on next write? */

    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* processor clock (72 MHz), not external ref */
                  | SysTick_CTRL_TICKINT_Msk     /* raise the exception on count to 0 */
                  | SysTick_CTRL_ENABLE_Msk;     /* start counting */
}
```

Note: writing CTRL last starts it. Also note that in a real CMSIS header there's `SysTick->CTRL` with mask definitions; fine.

Additional explanation: reload = 72,000,000/1000 - 1 = 71,999. Counting down from 71999 to 0 inclusive = 72000 ticks = 1 ms.

Mention NVIC: outside the code block, note that NVIC must be enabled with NVIC_EnableIRQ(SysTick_IRQn) — since the struct/definitions given don't provide NVIC access, do it in main via NVIC functions from device header, or manually write to NVIC ISER at 0xE000E100: *(volatile uint32_t*)0xE000E100 = 1<<... Actually SysTick IRQ number is -1, so bit 28 in ISER[0] (0xE000E100): 1UL<<28. I could offer optional add-on code but keep the required function pure.

Also should mention that the handler must be named SysTick_Handler (weak default) and must be non-empty; also flag that at 72 MHz with 1 ms interrupts, that's fine.

I'll give the code block with the function plus a short note. Maybe include the optional NVIC snippet as a separate block clearly labeled optional. The instruction says give complete C code in one ```c code block — so keep the main answer in one block; I can put the optional NVIC line inside the same block as a comment or as a second block. Safer: one code block with systick_init, and mention NVIC in prose with a tiny optional snippet. Actually "Give the complete C code in one ```c code block" — I'll put everything (the function) in one block and mention the NVIC requirement in prose, possibly with a second small block. Let me just keep one block and put the NVIC call as a comment inside the function? That would technically be calling a function not in the allowed defs. I'll mention in prose.

Let me write it well.
</thinking>

## Code

```c
/* 72 MHz core clock (STM32F1), SysTick = 1 ms tick source */

#define CPU_CLK_HZ      72000000UL                 /* core clock feeding SysTick */
#define TICK_PERIOD_US  1000UL                     /* 1 ms                       */

/* Number of clock edges to count = CPU_CLK_HZ / 1000 = 72000.
   The counter is DOWN and reloads, and it counts the reload value
   *and* zero, so the LOAD register must be programmed one less:
   72000 - 1 = 71999.                                                      */
#define SYSTICK_RELOAD  (CPU_CLK_HZ / (TICK_PERIOD_US / 1000UL) - 1UL)

void systick_init(void)
{
    SysTick->LOAD = SYSTICK_RELOAD;   /* 71999  -> 72000 ticks = 1 ms        */
    SysTick->VAL  = 0UL;              /* clear the down-counter (write-any)  */

    /* Write CTRL last: with ENABLE set, the timer starts counting immediately. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk    /* clock = core clock (72 MHz),
                                                     not the external ref clock */
                  | SysTick_CTRL_TICKINT_Msk      /* request the exception at 0 */
                  | SysTick_CTRL_ENABLE_Msk;      /* start the counter         */
}
```

## Notes / gotchas

- **Reload value:** `72000000 / 1000 - 1 = 71999`. Programming `71999` gives exactly 72000 cycles (71999 → 0 inclusive), i.e. 1 ms. A common bug is writing `72000`, which yields 1.0000139 ms.
- **CLKSOURCE:** the mask must be *set* to select the processor clock (FCLK = 72 MHz here). Clearing it would select the external reference clock (typically HCLK/8 = 9 MHz on F1), making the period 8 ms instead.
- **Order matters:** set `LOAD` and clear `VAL` before setting `CTRL`'s ENABLE bit; writing CTRL last guarantees a clean, correctly-perioded first tick.
- **NVIC:** `SysTick_CTRL_TICKINT_Msk` only raises the request at the SysTick peripheral; the Cortex-M nested vectored interrupt controller must also unmask it, otherwise no handler ever runs. `SysTick_IRQn` is `-1`, so it's bit 28 of `ISER[0]`:

  ```c
  NVIC_EnableIRQ(NVIC_SysTick_IRQn);   /* or, by hand: */
  /* *(volatile uint32_t *)0xE000E100UL = 1UL << 28; */
  ```
  This needs the device's CMSIS core header (`NVIC_EnableIRQ`), which isn't in the list you gave, so it's left out of the function above — call it from `main()` (or add it if you're allowed to use the full CMSIS API).
- **Handler:** the ISR must be named `SysTick_Handler` (matching the vector-table/startup file) and must not touch `SysTick->VAL` unnecessarily — reading `VAL` clears it. Keep the ISR short; at 1 ms you have 72000 cycles of budget.
- **Overflow check:** the 24-bit `LOAD` holds up to 16777215, so 71999 fits comfortably. For a 1 µs tick you'd need `72 - 1`, but the interrupt rate (1 MHz) would be impractical.