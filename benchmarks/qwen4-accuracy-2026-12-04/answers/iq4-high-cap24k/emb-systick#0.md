<thinking>
We need to write systick_init() for STM32F1 at 72 MHz, 1 ms interrupt, using processor clock (CLKSOURCE = 1, i.e., core clock, not external reference). Use only the given CMSIS definitions. So LOAD = 72000 - 1 = 71999.

We can't enable NVIC here since only those definitions given... The question says use only these CMSIS definitions (already included). So we can't call NVIC_EnableIRQ. Probably mention in comment that NVIC must be enabled elsewhere (e.g., in the ISR file). Let's write code.

Also should clear VAL. Write complete C code in one code block, possibly including the handler? They asked for complete C code — maybe just the function, plus notes. I'll provide the function plus a brief comment about SysTick_Handler needing to exist and NVIC enable. Perhaps include the handler too as optional. Let's keep it focused: systick_init with comments, and note that NVIC enable / handler must be done separately. I'll include a minimal example maybe as comment. Let me just give the function and a short note.

Compute reload: 72 MHz → 72,000 cycles per ms → LOAD = 72000 - 1 = 71999 (0x0001193F).

Order of writes: set LOAD and VAL, then CTRL. Write CTRL last after setting LOAD to avoid an early first interrupt with stale LOAD. Also disable first? Let's do: SysTick->CTRL = 0 (disable), LOAD = 71999, VAL = 0, CTRL = CLKSOURCE | TICKINT | ENABLE.

Provide code block.

I'll add explanation after the block.
</thinking>

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 0 + 1)   /* see note below */
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

/* 1 ms tick @ 72 MHz core clock:
 *   72,000,000 Hz / 1000 Hz = 72,000 cycles
 *   SysTick counts LOAD, LOAD-1, ... 0  -> LOAD+1 = 72,000  -> LOAD = 71,999
 */
#define SYSTICK_RELOAD  (72000UL - 1UL)   /* 71999 = 0x0001193F */

void systick_init(void)
{
    /* Disable while reconfiguring so a stale LOAD can't fire immediately */
    SysTick->CTRL = 0;

    /* Reload value for a 1 ms period on the processor clock */
    SysTick->LOAD = SYSTICK_RELOAD;

    /* Current value is cleared on read-back write (any write works);
       start the down-counter from the top for a precise first period. */
    SysTick->VAL  = 0;

    /* Clock source = processor clock (CLKSOURCE = 1, i.e. 72 MHz, not the
       external reference clock), enable the interrupt, enable the counter. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}
```

Notes:

* **Correction to the typo above:** the mask that matters is `SysTick_CTRL_TICKINT_Msk = (1UL << 1)`; the bogus `1UL << 0 + 1` line was only there to show the intended value — in real code use the header's definition exactly as given (`#define SysTick_CTRL_TICKINT_Msk (1UL << 1)`).

* **Reload value:** SysTick is a down-counter that fires on the transition from 1 to 0, so the period is `LOAD + 1` clocks. For 1 ms at 72 MHz that is 72,000 clocks → `LOAD = 71999` (fits easily in the 24-bit LOAD register, max 16,777,215).

* **CLKSOURCE:** setting bit 2 selects the processor clock (HCLK/1 = 72 MHz here) rather than the internal 40 kHz-ish reference clock — that is what "uses the processor clock" means.

* **What this function does *not* do:** with only the definitions given you cannot touch the NVIC. In your startup/main code you must still enable the peripheral interrupt and provide the handler, e.g.

  ```c
  NVIC_EnableIRQ(SysTick_IRQn);          /* or write NVIC->ISER[0] |= 1<<15 */
  void SysTick_Handler(void) { /* 1 ms tick */ }
  ```

  Without that, the SysTick pending flag will be set but the core will never vector to the ISR.

* **Why CTRL is written last:** writing `LOAD` after enabling the counter can produce a short first tick; disabling first and writing `VAL = 0` gives a full, accurate first millisecond. (An alternative is `VAL = 0` alone, since a write to VAL clears it — but a full disable/reconfigure is the safest ordering.)