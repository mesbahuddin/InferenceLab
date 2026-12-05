<thinking>
We need to write systick_init for STM32F1 at 72 MHz, SysTick every 1 ms, using processor clock (CLKSOURCE = processor clock, i.e., set the CLKSOURCE bit). LOAD = 72000 - 1.

Also should enable the NVIC IRQ for SysTick (exception 15). But they said use only these CMSIS definitions. The NVIC enable requires NVIC definitions... Hmm. The prompt says "Use only these CMSIS definitions (they are already included)". So we can only use those. The SysTick exception is enabled by default at priority 0 (actually default priority for SysTick in Cortex-M3 is 1, fixed), so it's enabled in NVIC by default. So no NVIC call needed necessarily. But we could mention it. Perhaps best to note that NVIC_EnableIRQ for SysTick is typically enabled by default / or you may need it. Since they restrict to given definitions, I'll write the register-only version and add a comment noting the NVIC consideration (SysTick IRQ is enabled by default in NVIC at priority 1 on Cortex-M3; if your startup code disabled it, call NVIC_EnableIRQ(SysTick_IRQn)).

Write:

```c
#define CPU_HZ   72000000UL
#define SYSTICK_HZ 1000UL
#define SYSTICK_RELOAD (CPU_HZ / SYSTICK_HZ - 1UL)

void systick_init(void)
{
    SysTick->LOAD = SYSTICK_RELOAD;   /* 72000 - 1 counts per 1 ms */
    SysTick->VAL  = 0U;               /* clear current value -> resets counter */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* processor clock (HCLK, 72 MHz) */
                  | SysTick_CTRL_TICKINT_Msk     /* enable SysTick exception */
                  | SysTick_CTRL_ENABLE_Msk;     /* start the counter */
}
```

Note: writing VAL clears it (any write clears, and read returns current). Also mention handler must exist: void SysTick_Handler(void).

Also mention checking CALIB isn't needed since we use processor clock not reference clock.

Note LOAD max is 0x00FFFFFF (24-bit), 71999 fits.

Add explanation. Also mention that writing CTRL last starts counting.

Provide one code block with the code and comments. Maybe also include a minimal SysTick_Handler stub guarded by comment? I'll include the handler as separate note outside the block? The requirement: "Give the complete C code in one ```c code block." I'll include the handler stub in the block too maybe optional. I'll include it but note that it must be defined somewhere.

Let me write clean answer.
</thinking>

## Code

```c
#include <stdint.h>

/* SysTick register block (24-bit down counter) */
typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)   /* 1 = processor clock (FCLK) */
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)   /* 1 = assert exception on wrap */
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)   /* 1 = counter runs            */

#define CPU_CLK_HZ      72000000UL              /* core clock, STM32F1 @ 72 MHz */
#define SYSTICK_HZ      1000UL                  /* 1 ms tick                    */

/* Counter counts down LOAD -> 0, then reloads: that is LOAD+1 ticks per period.
   72 000 000 / 1000 = 72000 ticks  =>  LOAD = 72000 - 1 = 71999
   (fits easily in the 24-bit LOAD field, max 0x00FFFFFF) */
#define SYSTICK_RELOAD  ((CPU_CLK_HZ / SYSTICK_HZ) - 1UL)

void systick_init(void)
{
    SysTick->LOAD = SYSTICK_RELOAD;   /* 71999 -> period of exactly 1 ms      */

    SysTick->VAL  = 0UL;              /* any write clears the counter, so the
                                          first period is a full 1 ms         */

    /* CTRL is written last: setting ENABLE starts an already-configured timer */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk  /* clock source = processor clock,
                                                    not the external reference   */
                  | SysTick_CTRL_TICKINT_Msk    /* SysTick exception requested  */
                  | SysTick_CTRL_ENABLE_Msk;    /* start the counter            */
}

/* Weak default so the vector table always has something to call; put your real
   1 ms bookkeeping here. Keep it short - it runs every millisecond. */
void SysTick_Handler(void)
{
    /* e.g. tick_ms++;  set flags for the scheduler */
}
```

## Notes

* **Why `LOAD = 71999`:** the counter decrements `LOAD, LOAD-1, … , 1, 0` and reloads on the transition from 0, which is `LOAD + 1` clock cycles. With the processor clock selected, that is `72000 / 72 000 000 s = 1 ms`.
* **CLKSOURCE:** on the Cortex‑M3 core, `CLKSOURCE = 1` selects the core clock (FCLK = HCLK = 72 MHz here); `0` would select the external reference clock, whose frequency is unknown, which is why `CALIB` is not used.
* **NVIC:** the SysTick exception (#15) is enabled in the NVIC by default on reset, so no `NVIC_EnableIRQ()` is needed with only the definitions given. If your startup code or an earlier init clears it, you must also enable exception 15 in `NVIC->ISER[0]`.
* Ordering matters: `LOAD` and `VAL` are programmed before `CTRL`, so the timer never starts with a stale reload value; clearing `VAL` guarantees the first interrupt comes a full 1 ms later rather than part-way through a period.