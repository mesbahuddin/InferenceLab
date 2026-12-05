<thinking>
Standard STM32F4 GPIO: MODER 2 bits per pin, PA5 is bits 11:10. Write with RMW to preserve other pins.

Note: GPIOA is already defined; the function is presumably part of HAL, but just write plain code.

RMW: read, clear mask, set value.

Also could mention BSRR etc but only MODER asked.

Note the struct's LCKR etc; fine.

Should I use HAL? The question says clock already on. Just write register code.

Also note MODER may be locked; ignore.

Provide code with comment about 2 bits/pin.
</thinking>

## Key point

On the STM32F4 each pin owns **2 bits** of `MODER` (pin *n* → bits `[2n+1 : 2n]`). For PA5 that's bits **11:10**. So you must do a *read‑modify‑write*: clear only those two bits, then OR in `01`. Writing a whole word would clobber the mode of every other pin.

```c
#include <stdint.h>

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR,
                       IDR, ODR, BSRR, LCKR, AFR[2];
} GPIO_TypeDef;

#define GPIOA ((GPIO_TypeDef *)0x40020000UL)

/* PA5 -> general purpose output (MODER = 01), other pins untouched */
void pa5_output(void)
{
    volatile uint32_t *moder = &GPIOA->MODER;

    const uint32_t pin_mask = 3UL << (2U * 5U);  /* bits 11:10 = PA5 */
    const uint32_t pin_val  = 1UL << (2U * 5U);  /* 01 = output      */

    uint32_t tmp = *moder;        /* read current value               */
    tmp &= ~pin_mask;             /* clear only PA5's two bits        */
    tmp |=  pin_val;              /* set PA5 to 01 (output)           */
    *moder = tmp;                 /* single write-back                */
}
```

## Notes

- `3UL << (2*5)` = `0x00000C00` — the mask for PA5 only.
- `1UL << (2*5)` = `0x00000400` — the `01` (output) value shifted into place.
- The read/write happens on a `volatile` pointer, so the compiler can't reorder or elide it, and the RMW guarantees other pins keep their reset/previous `MODER` settings.
- If you want the pin actively driven rather than high‑Z‑free open‑drain, also set `OTYPER` bit 5 = 0 (push‑pull) and optionally `OSPEEDR` bits 11:10 for edge rate — same RMW pattern.
- On a real device you'd normally also want `LCKR` handling if the pin has been locked, and you'd typically use `BSRR`/`ODR` to actually toggle the level.