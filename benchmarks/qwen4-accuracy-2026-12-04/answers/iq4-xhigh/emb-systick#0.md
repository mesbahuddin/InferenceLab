<thinking>
We need to write systick_init(void) for STM32F1 at 72 MHz, SysTick interrupt every 1 ms using processor clock (CLKSOURCE = processor clock, i.e., set CLKSOURCE bit).

Reload value = 72000000 / 1000 - 1 = 72000 - 1 = 71999.

Complete code in one code block.

Note: the struct given has CTRL, LOAD, VAL, CALIB in that order — matches actual hardware layout.

Let me write:

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

/* 72 MHz core clock, 1 ms tick */
#define CPU_hz    72000000UL
#define TICK_HZ   1000UL

void systick_init(void)
{
    /* Reload so that the counter counts (CPU_hz/TICK_HZ) clocks:
       SysTick fires when the counter reaches 0, so load N-1. */
    SysTick->LOAD = (CPU_hz / TICK_HZ) - 1UL;   /* 71999 */
    SysTick->VAL  = 0UL;                        /* clear current value */

    /* Source = processor clock (HCLK), enable the interrupt, enable the counter */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Also mention ISR: `void SysTick_Handler(void)`. Maybe add a note. Also mention NVIC enable not needed for SysTick (it's fixed exception 15, already enabled by TICKINT). Provide explanation.

I should give the complete code in one code block, including the given definitions maybe. I'll include the function plus optionally a handler example. Keep it focused.

Let me note that the definitions are already included, so the code block can just contain the function, but including them is harmless. I'll provide the function primarily and mention.

I'll add explanation after: load value 71999, writing any value to CTRL, order matters (enable last in a single write), CALIB is unused since processor clock is always present unlike external reference.

Also note NVIC: SysTick_IRQn = 15, but no NVIC enable needed. Optionally show enabling in NVIC if desired. Keep note.
</thinking>

```c
/* Assumes the CMSIS definitions given above (SysTick_Type, SysTick, CTRL masks)
 * are already in scope, and that the core clock is 72 MHz. */

#define CPU_CLK_HZ   72000000UL   /* 72 MHz core clock (HCLK = SYSCLK = 72 MHz) */
#define TICK_HZ      1000UL       /* we want a tick every 1 ms */

void systick_init(void)
{
    /* Number of processor clocks per tick.  SysTick counts down and asserts
     * the exception when it reaches 0, so the reload value is N-1.
     * 72000000 / 1000 - 1 = 71999 */
    SysTick->LOAD = (CPU_CLK_HZ / TICK_HZ) - 1UL;

    /* Clear the current value so the first period is a full 1 ms */
    SysTick->VAL = 0UL;

    /* CTRL is a single volatile word: configure everything with one write.
     *  CLKSOURCE = 1 -> processor clock (not the external reference),
     *  TICKINT   = 1 -> raise SysTick exception on count to 0,
     *  ENABLE    = 1 -> start the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Notes:

- `LOAD = 71999` gives exactly 72000 clocks per interrupt → 72000000/72000 = 1000 ticks/s = 1 ms.
- `CALIB` is deliberately ignored: it is only meaningful when using the external reference clock (CLKSOURCE = 0); the processor clock needs no calibration.
- No `NVIC_EnableIRQ()` call is needed — SysTick is exception 15 and the `TICKINT` bit is what enables delivery. (If you prefer, you can also write to `NVIC->ISER[0]` bit 15; it is harmless but redundant.)
- Your tick ISR must be named `SysTick_Handler` and must be short; if you use it for a software counter, declare the counter `volatile`.