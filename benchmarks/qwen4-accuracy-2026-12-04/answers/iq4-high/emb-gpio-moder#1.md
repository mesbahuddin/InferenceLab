<thinking>
The task: write PA5 into output mode (MODER = 01) without affecting other pins. MODER has 2 bits per pin. PA5 is pin 5, so bits [11:10]. Use read-modify-write, or write mask of 0x3 << 10 to clear then set 0x1 << 10. Best practice: 

GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2*5))) | (1UL << (2*5));

Or simpler using BSRR-like: write only the two bits: since we want 01, we can clear bits 10 and 11 then set bit 10. Use a masked write:

GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);

Note: A read-modify-write on a volatile register is fine here for a single-threaded context; alternatively, since we're setting to 01, we could write GPIOA->MODER = (GPIOA->MODER & ~(1UL<<10)) | (1UL<<10) — actually setting bit 10 alone is enough only if bit 11 is currently 0. Bit 11 being 0 at reset (all MODER resets to 00), so setting only bit 10 would work, but not robust. The safe approach uses mask. Also could do it in a single write without read: MODER only allows write... actually reading is needed to preserve other pins. Alternative single-write trick: you can't atomically do it without RMW unless you use a mask-based write. The standard is RMW.

Provide complete code with explanation. Also maybe include an alternative note. Let me write it cleanly with #define for pin.

I'll also mention that only the two bits for pin 5 are modified and write is atomic on a 32-bit bus (single store).

Provide code block.
</thinking>

```c
#include <stdint.h>

typedef struct {
    volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR,
                      IDR, ODR, BSRR, LCKR, AFR[2];
} GPIO_TypeDef;

#define GPIOA ((GPIO_TypeDef *)0x40020000UL)

/* Pin number and its 2-bit MODER field position (2 bits per pin) */
#define PIN        5U
#define MODER_POS  (2U * PIN)          /* bit 10 */
#define MODER_MASK (3UL << MODER_POS)  /* 0x00000C00 : the two bits of PA5 */
#define MODER_OUT  (1UL << MODER_POS)  /* 0x00000400 : value 01 = output   */

void pa5_output(void)
{
    /* Read-modify-write: only PA5's two MODER bits are touched;
       every other pin's 2-bit field is preserved from the read-back value.
       The final store is a single 32-bit write, so no other field can be
       disturbed by this instruction. */
    GPIOA->MODER = (GPIOA->MODER & ~MODER_MASK) | MODER_OUT;
}
```

Notes:

- `MODER` holds 2 bits per pin, `00`=input, `01`=general-purpose output, `10`=alternate, `11`=analog. Pin 5 therefore occupies bits [11:10], i.e. mask `3 << 10 = 0xC00`.
- Writing `1UL << 10` alone would also work after reset (the whole of `MODER` resets to `0x00000000`, so bit 11 is already `01`'s upper half), but the mask-and-set version is correct regardless of whatever PA5's mode already was.
- The register is declared `volatile`, so the compiler must actually perform the read and the store. The only hazard is a read-modify-write racing another thread that edits the same register; if that were possible you'd guard it with a critical section or use `BSRR`-style registers, which `MODER` does not provide.