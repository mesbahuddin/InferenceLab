<thinking>
We need to write systick_init for STM32F1 at 72 MHz, SysTick with processor clock (CLKSOURCE = 1), reload = 72000 - 1, enable interrupt and counter.

Provide complete C code in one code block. Maybe include handler note. Let's write clean code with explanation.

Reload value: 72 MHz / 1000 = 72000 ticks; LOAD = 72000 - 1 = 71999 to get exactly 72000 ticks per interrupt (counts down 71999..0 = 72000 ticks).

Complete code:

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 2)... 
```

Careful — must match given definitions. TICKINT is 1<<1, ENABLE 1<<0.

Write:

```c
#define CORE_CLOCK_HZ 72000000UL
#define SYSTICK_PERIOD_US ... 
```

Simple:

```c
void systick_init(void)
{
    SysTick->LOAD = (CORE_CLOCK_HZ / 1000UL) - 1UL;  /* 71999 -> 72000 clock ticks per tick */
    SysTick->VAL  = 0UL;                             /* clear current value, start from LOAD */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk      /* clock = core clock (72 MHz) */
                  | SysTick_CTRL_TICKINT_Msk        /* enable the SysTick interrupt */
                  | SysTick_CTRL_ENABLE_Msk;        /* start the counter */
}
```

Also add the ISR example with a volatile tick counter, and note NVIC_EnableIRQ isn't available in listed defs so mention. Perhaps mention that you also need to enable SysTick IRQ 12 in NVIC (not available with given defs), and SysTick_Handler.

I'll provide the code block including handler and counter, plus brief notes outside the block.

Ordering: writing CTRL last after setting LOAD and VAL ensures counter starts only once configured; also CTRL is the last write which starts counting. Note clearing VAL.

Let me write the answer.
</thinking>

## Code

```c
#include <stdint.h>

/* ---- CMSIS definitions (already provided) ------------------------------ */
typedef struct {
    volatile uint32_t CTRL;   /* offset 0x00 : control and status          */
    volatile uint32_t LOAD;   /* offset 0x04 : reload value                */
    volatile uint32_t VAL;    /* offset 0x08 : current value (reads clear) */
    volatile const uint32_t CALIB; /* offset 0x0C : calibration value       */
} SysTick_Type;

#define SysTick                     ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk  (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk    (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk     (1UL << 0)

/* ---- Configuration ------------------------------------------------------ */
#define CORE_CLK_HZ     72000000UL   /* STM32F1 core clock  */
#define TICK_PERIOD_US  1000UL       /* 1 ms                */
#define RELOAD_VALUE    ((CORE_CLK_HZ / (1000000UL / TICK_PERIOD_US)) - 1UL)
                        /* = 72000 - 1 = 71999             */

/* Number of 1 ms ticks elapsed since systick_init() */
volatile uint32_t sysTick_ms = 0;

/* ---- Initialisation ----------------------------------------------------- */
void systick_init(void)
{
    SysTick->LOAD = RELOAD_VALUE;  /* 71999 -> 72000 core clocks per period */
    SysTick->VAL  = 0UL;           /* clear the down-counter (any write clears it) */

    /* CTRL is written last: this both selects the clock source and
       starts the counter with the interrupt already enabled.            */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* bit2 = 1 : use processor clock (72 MHz),
                                                    not the external ref clock (HCLK/8) */
                  | SysTick_CTRL_TICKINT_Msk     /* bit1 = 1 : assert CPU interrupt on wrap */
                  | SysTick_CTRL_ENABLE_Msk;     /* bit0 = 1 : start the counter            */
}

/* ---- Interrupt handler -------------------------------------------------- */
/* Vector name required by the STM32F1 startup / vector table.             */
void SysTick_Handler(void)
{
    sysTick_ms++;      /* fires every 1 ms */
}
```

## Notes

**Reload arithmetic.** The counter is a down-counter: it loads `LOAD`, counts to 0, then wraps and takes `LOAD` again. That is `LOAD + 1` clock cycles per interrupt, so `LOAD = 72 000 − 1 = 71999` gives exactly 72 000 core clocks = 1.000 ms. (Using `LOAD = 72000` would give 1.0000139 ms.)

**Clock source.** On the Cortex‑M3 the `CLKSOURCE` bit selects the processor clock (`1`) or the external reference clock `HCLK/8` (`0`). Setting bit 2 is required for the above arithmetic to be valid — otherwise the period would be 8 ms.

**Ordering.** `LOAD` and `VAL` are programmed before `CTRL`, so the counter never runs for one period with an undefined reload value, and enabling `TICKINT` together with `ENABLE` in the single `CTRL` write avoids a spurious interrupt from a partially configured state.

**Outside this file.** The definitions given do not include the NVIC, so the SysTick interrupt (exception 15, IRQ number −1 / "SysTick" in CMSIS terms) must still be unmasked somewhere, e.g. with `NVIC_EnableIRQ(SysTick_IRQn);` from the real `core_cm3.h`, and the CMSIS `SysTick_Handler` must be linked (it is referenced by the startup vector table). `CALIB` is left unused: on the Cortex‑M3 it is read‑only and holds the reload value for a 10 ms period with the reference clock, which is not needed here.