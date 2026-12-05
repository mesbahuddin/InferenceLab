<thinking>
The reload value: 72 MHz, 1 ms → 72000 cycles → LOAD = 72000 - 1 = 71999. Note LOAD max is 0x00FFFFFF (24 bits), 71999 fits.

Write code.
</thinking>

## Solution

```c
#include <stdint.h>
typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

#define CPU_HZ        72000000UL   /* 72 MHz core clock            */
#define TICK_HZ       1000UL       /* 1 ms interrupt period         */
#define RELOAD_VALUE  (CPU_HZ / TICK_HZ - 1UL)   /* 71999           */

void systick_init(void)
{
    /* 1. Set the reload value. The counter counts down RELOAD+1 times,
          so 72000 core clocks = 1 ms. LOAD is a 24-bit field; 71999
          (0x0001193F) fits comfortably. */
    SysTick->LOAD = RELOAD_VALUE;

    /* 2. Clear the current value so the first tick lasts a full period
          and no spurious count-down from a previous run remains. */
    SysTick->VAL = 0UL;

    /* 3. Enable the counter, enable the interrupt, and select the
          processor clock (CLKSOURCE = 1) rather than the external
          reference clock. Writing the three bits together is atomic
          and leaves nothing else in CTRL modified. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |
                    SysTick_CTRL_TICKINT_Msk   |
                    SysTick_CTRL_ENABLE_Msk;
}

/* Interrupt handler that must exist, otherwise the Cortex-M3 will
   vector to the default handler when SysTick fires. */
void SysTick_Handler(void)
{
    /* Called every 1 ms. Keep it short; no need to clear VAL, the
       hardware reloads and restarts automatically, and the pending
       flag clears itself on exception entry. */
}
```

### Notes

- **Count direction:** SysTick is a *down* counter from `LOAD` to `0`, then reloads. That is `LOAD + 1` cycles per period, hence the `- 1UL`.
- **Width limit:** `LOAD` is 24 bits (max 0x00FFFFFF = 16 777 215). At 72 MHz the minimum period is ~233 ns, so 1 ms is fine — but a 72 MHz / 1 Hz configuration would not fit and would need prescaling by ticking several interrupts per second.
- **Order of writes:** `LOAD` and `VAL` are set while the counter is still disabled, and `CTRL` is written last in a single store. If `ENABLE` were set first, a partially programmed timer could fire an interrupt with a stale reload value.
- **`CLKSOURCE`:** Setting bit 2 selects the core clock (HCLK), which is what you want for a precise millisecond tick. Clearing it would select the much slower external reference clock (typically HCLK/8), giving a ~7.1 ms period instead.
- **Interrupt latency:** the first interrupt arrives exactly 1 ms after `ENABLE` is written; subsequent ones are automatically periodic because the reload is hardware-driven.