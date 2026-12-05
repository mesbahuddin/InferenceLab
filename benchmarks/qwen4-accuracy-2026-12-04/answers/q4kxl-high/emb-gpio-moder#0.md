<thinking>
The user wants code that sets PA5 to output mode (MODER = 01, 2-bit field) without affecting other pins. Use read-modify-write with mask and shift. MODER bits for pin 5: shift = 5*2 = 10, mask = 3 << 10.

Write complete code.

Also careful: should not modify other pins. Read-modify-write is fine. Alternatively use BSRR-style, but MODER doesn't have that. Could also use write of just the field... but MODER is a plain register.

Let me write:

```c
#include <stdint.h>
typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2]; } GPIO_TypeDef;
#define GPIOA ((GPIO_TypeDef *)0x40020000UL)

void pa5_output(void)
{
    const uint32_t shift = 2u * 5u;              /* 10 */
    const uint32_t mask  = 3u << shift;          /* 0x00000C00 */
    uint32_t tmp = GPIOA->MODER;                 /* read current value */
    tmp &= ~mask;                                /* clear only PA5's field */
    tmp |= (1u << shift);                        /* 01 = general purpose output */
    GPIOA->MODER = tmp;                          /* single 32-bit write-back */
}
```

Could also add note about atomicity/interrupts, and that a compiler barrier isn't needed because volatile. Maybe mention alternative write-only approach.

I'll present the code block and brief explanation.
</thinking>

## Code

```c
#include <stdint.h>

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR,
                      IDR, ODR, BSRR, LCKR, AFR[2];
} GPIO_TypeDef;

#define GPIOA ((GPIO_TypeDef *)0x40020000UL)

/* Put PA5 in general-purpose output mode (MODER = 01) without touching
 * any other pin's mode setting.                                   */
void pa5_output(void)
{
    const uint32_t shift = 2u * 5u;        /* pin 5 -> bits [11:10]  */
    const uint32_t mask  = 3u << shift;    /* 0x00000C00             */

    uint32_t tmp = GPIOA->MODER;           /* read-modify-write      */
    tmp &= ~mask;                          /* clear only PA5's field */
    tmp |= (1u << shift);                  /* 01 = GP output         */
    GPIOA->MODER = tmp;                    /* one aligned 32-bit store */
}
```

## Why it is written this way

* **Field width/position:** each pin owns 2 bits in `MODER`, pin *n* at bits `[2n+1 : 2n]`, so PA5 is `shift = 10`, `mask = 0x00000C00`. Writing `1u << 10` sets the field to `01`; `00` = input, `10` = alternate, `11` = analog.
* **Read-modify-write** (`tmp &= ~mask; tmp |= ...`) guarantees no other pin's mode is disturbed — writing a whole word with hard-coded constants would reset PA0–PA4, PA6–PA15 to input.
* **Single aligned 32-bit store** to a `volatile uint32_t` means one `STR` instruction: no read/write tearing, and the compiler must not cache or reorder the access (that is what the `volatile` is for).
* **No bit-band/atomicity hazard:** unlike `ODR`/`BSRR`, `MODER` has no atomic set/clear alias. If this routine could be called from an ISR while a main-loop task is also modifying `MODER`, protect the RMW with `__disable_irq()/__enable_irq()` (or make sure only one context touches `MODER`).

A minimal variant if you want to avoid the RMW entirely (e.g. you know nothing else writes `MODER` and the reset value is all-zeroes) would be `GPIOA->MODER = (1u << 10);` — but that is exactly the assumption "without changing any other pin's mode" forbids, so the read-modify-write version above is the safe answer.

Follow-up: `MODER` alone only makes the pin a *high-impedance-free output driver*; you still need `OTYPER` (push-pull, default 0), `OSPEEDR` (speed) and `PUPDR` (default none) as desired, then set the level via `GPIOA->BSRR = 1u << 5;` / `GPIOA->BSRR = 1u << (16+5);` or `GPIOA->ODR`.