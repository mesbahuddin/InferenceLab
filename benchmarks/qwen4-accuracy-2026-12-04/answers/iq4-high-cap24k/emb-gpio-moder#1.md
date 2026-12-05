<thinking>
The task: write PA5 into output mode (MODER = 01) without affecting other pins. MODER has 2 bits per pin. PA5 is bits [11:10]. Read-modify-write with mask.

Note: writing 01 = output. Use read-modify-write:

```c
void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2 * 5))) | (1UL << (2 * 5));
}
```

Since GPIOA clock already on, safe to read. Also note volatile struct — fine.

Maybe also mention alternative. Provide complete code in one block including definitions? The definitions are included; give complete C code — I'll include the function, maybe with the given definitions for completeness. I'll just provide the function plus the definitions optionally. Let's give the function with brief explanation.

Also careful: MODER reset value for GPIOA on STM32F4 is 0xA8000000 (PA2, PA3 analog... actually reset: MODER = 0x00000000 on F4 for most ports; for GPIOA reset value 0x00000000? Let me recall: On STM32F4, GPIOA MODER reset = 0x00000000 (all inputs). Actually STM32F407 MODER reset value is 0x00000000 for all ports. Hmm, I think for F4 MODER resets to 0. For F1 it's 0x44000000. Doesn't matter—read-modify-write is safe either way.

Provide code.

Maybe use a masked-write style avoiding read (RMW) — but read-modify-write is the standard approach and safe since single-threaded. I'll show that plus note.

Write the answer.
</thinking>

## Code

```c
#include <stdint.h>

typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR,
                           IDR, ODR, BSRR, LCKR, AFR[2]; } GPIO_TypeDef;

#define GPIOA ((GPIO_TypeDef *)0x40020000UL)

/* Put PA5 into general-purpose output mode (MODER = 01)
   using a read-modify-write so no other pin's 2-bit field is touched. */
void pa5_output(void)
{
    const uint32_t shift = 2u * 5u;      /* PA5 -> MODER bits [11:10] */
    const uint32_t mask  = 3uL << shift;/* 0b11 covering just PA5     */

    uint32_t tmp = GPIOA->MODER;         /* read current value        */
    tmp &= ~mask;                        /* clear PA5's two bits      */
    tmp |=  1uL << shift;                /* set them to 01 = output   */
    GPIOA->MODER = tmp;                  /* single 32-bit write-back  */
}
```

## Why this works

* `MODER` encodes **two bits per pin**, with pin *n* occupying bits `[2n+1 : 2n]`. For PA5 that is bits `[11:10]` (shift 10, mask `0x00000C00`).
* `00` = input, `01` = general-purpose output, `10` = alternate function, `11` = analog.
* Writing the whole register with a constant (e.g. `GPIOA->MODER = 0x00000400;`) would clear every *other* pin back to input mode — that's exactly what must be avoided, hence the read‑modify‑write with an explicit mask.
* The read is safe because the GPIOA clock is already enabled (accessing a clock-gated peripheral's registers can hang or fault on some families; here it's fine).
* The intermediate value is accumulated in a local, so the peripheral is written exactly once, and the `volatile` qualifier guarantees the compiler doesn't elide or reorder the access.