<thinking>
The reload value for 1 ms at 72 MHz: 72000 - 1 = 71999.

Write complete code.
</thinking>

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

/* 1 ms tick count for a 72 MHz processor clock */
#define SYSTICK_RELOAD_VALUE   (72000UL - 1UL)   /* 72,000,000 / 1000 = 72,000 cycles */

void systick_init(void)
{
    /* Stop the counter and clear the pending compare flag before reprogramming */
    SysTick->CTRL = 0U;
    SysTick->VAL  = 0U;

    /*
     * Number of counts between interrupts.  The counter is down-counter,
     * so it counts RELOAD+1 cycles (72000) before the COUNTFLAG/exception
     * is raised -> exactly 1 ms at 72 MHz.
     */
    SysTick->LOAD = SYSTICK_RELOAD_VALUE;

    /* Clear any stale value left from a previous run */
    SysTick->VAL = 0U;

    /*
     * CTRL =
     *   CLKSOURCE : 1 -> processor clock (HCLK = 72 MHz), not the
     *                 external reference clock
     *   TICKINT   : 1 -> assert the SysTick exception on count to 0
     *   ENABLE    : 1 -> start the counter
     */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}

/* Handler to be implemented by the application (weak placeholder here) */
void SysTick_Handler(void)
{
    /* called every 1 ms */
}
```

Notes:
- `LOAD = 71999` gives a period of `71999 + 1 = 72000` core clocks = 72000 / 72 MHz = 1 ms.
- Writing `CTRL = 0` first disables the timer so the new `LOAD` takes effect cleanly; clearing `VAL` removes any partial count so the first interrupt also occurs exactly 1 ms later.