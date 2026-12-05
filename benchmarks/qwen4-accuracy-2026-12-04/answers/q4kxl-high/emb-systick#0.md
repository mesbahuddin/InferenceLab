<thinking>
We need to write systick_init() for STM32F1 at 72 MHz, 1 ms interrupt, using processor clock (CLKSOURCE = 1).

Reload value = 72000 - 1 = 71999.

Complete code: set LOAD, clear VAL, set CTRL with CLKSOURCE | TICKINT | ENABLE.

Let me write it cleanly, maybe with a macro SYSTICK_RELOAD. Include the handler? The question only asks for systick_init. I'll provide the code block with the definitions maybe optional. Let's give complete code including a brief handler note? The prompt says "write void systick_init(void)". Provide code block.

Order matters: set LOAD first, then CTRL enabling with TICKINT; clear VAL by writing to VAL (any value clears it). Also should be careful that enabling with a stale LOAD could cause early interrupt; setting LOAD first is fine.

I'll write:

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

#define CORE_CLK_HZ   72000000UL
#define TICK_HZ       1000UL
#define RELOAD_VALUE  (CORE_CLK_HZ / TICK_HZ - 1UL)   /* 71999 */

void systick_init(void)
{
    SysTick->LOAD = RELOAD_VALUE;   /* 72 MHz / 1000 - 1 = 71999 counts per 1 ms */
    SysTick->VAL  = 0UL;            /* clear current value (write any value) */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk |  /* core clock (72 MHz), not HCLK/8 */
                    SysTick_CTRL_TICKINT_Msk   |  /* enable the SysTick exception */
                    SysTick_CTRL_ENABLE_Msk;      /* start the counter */
}
```

Add explanation. Maybe mention that the ISR must clear nothing (COUNTFLAG read) and that NVIC must enable SysTick IRQ (but on Cortex-M3 SysTick IRQ 15 — the NVIC enable is typically done via NVIC_EnableIRQ; but not part of the required code). I could mention optionally. The user said use only these CMSIS definitions, so don't use NVIC in the code. I'll mention in notes that the handler SysTick_Handler must be defined and NVIC must be enabled (e.g., via NVIC_EnableIRQ(15)) elsewhere.

Note: SysTick is a down counter that wraps; interrupt occurs on reaching 0, then reloads. The period is LOAD+1 = 72000 cycles = 1 ms.

Also mention avoiding early interrupt: since TICKINT is set together with ENABLE in a single write, no pending issue. Also can add a volatile dummy read to ensure write completion? Not required.

I'll present the answer.
</thinking>

## The code

```c
#include <stdint.h>

typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)

/* 72 MHz core clock, 1 kHz tick => 72 000 cycles per interrupt */
#define CORE_CLK_HZ   72000000UL
#define TICK_HZ       1000UL
#define SYSTICK_RELOAD (CORE_CLK_HZ / TICK_HZ - 1UL)   /* 71999 */

void systick_init(void)
{
    SysTick->LOAD = SYSTICK_RELOAD;  /* reload value: 71999 (72000 - 1) */
    SysTick->VAL  = 0UL;             /* writing any value clears the down-counter */

    /* One single write: processor clock source + interrupt enable + start.
       Doing it this way can never fire a spurious/early tick. */
    SysTick->CTRL = SysTick_CTRL_CLKSOURCE_Msk   /* CLKSOURCE = 1 -> core clock (72 MHz), not HCLK/8 */
                  | SysTick_CTRL_TICKINT_Msk     /* raise the SysTick exception on count-down to 0 */
                  | SysTick_CTRL_ENABLE_Msk;     /* start the counter */
}
```

## Why those numbers / details

- **Reload value.** SysTick is a 24‑bit *down* counter that reloads from `LOAD` on every wrap and asserts COUNTFLAG when it reaches 0. The period is therefore `LOAD + 1` core clocks, so for 1 ms at 72 MHz you need `72 000 000 / 1000 = 72 000` cycles → `LOAD = 71999`. (This is well inside the 24‑bit limit of 0x00FFFFFF.)
- **Clock source.** `CLKSOURCE = 1` selects the processor clock (72 MHz here). Clearing it would select the external reference HCLK/8 (9 MHz) and give an 8 ms tick — a classic bug.
- **Order of writes.** `LOAD` must be programmed before `ENABLE`; `VAL = 0` discards whatever was left in the counter so the first tick is a full 1 ms. Setting `TICKINT` and `ENABLE` in the same store avoids the counter running with interrupts disabled (pending flag) or enabling the interrupt before the counter is armed.
- **In the ISR** you don't clear the counter — the hardware reloads automatically. The COUNTFLAG bit (bit 16 of `CTRL`) is cleared by reading `CTRL` or by reading `VAL`; just read it if you want to detect a missed tick.

## Not part of this function (but needed for it to actually fire)

```c
volatile uint32_t tick_ms = 0;

void SysTick_Handler(void)   /* fixed vector name, IRQ 15 */
{
    tick_ms++;
}

/* elsewhere, once per boot: */
/* NVIC_EnableIRQ(15);  systick_init(); */
```

The SysTick exception still has to be un‑masked in the NVIC (IRQ 15 on Cortex‑M3) and you need a startup file / linker vector table that routes `SysTick_Handler`.