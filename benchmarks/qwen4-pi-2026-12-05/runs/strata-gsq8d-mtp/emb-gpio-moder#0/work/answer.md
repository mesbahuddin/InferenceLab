# PA5 as general-purpose output

Each pin owns 2 bits in `GPIOA->MODER`; pin *n* occupies bits `2n+1 : 2n`. For PA5 that is bits 11:10, and the required value is `01` (general-purpose output).

The code does a read-modify-write so no other pin's mode is touched:

```c
uint32_t moder = GPIOA->MODER;      // read current config
moder &= ~(3UL << 10);             // clear only PA5's 2-bit field
moder |=  (1UL << 10);             // write 01 for PA5
GPIOA->MODER = moder;              // single 32-bit write
```

Notes:
- The read-modify-write is done in a local copy and stored with one 32-bit write, so the MODER register is not left partially modified.
- `volatile` on the struct member guarantees the read and the write both happen (no caching/elision by the compiler).
- On an STM32F4 with bit-band or LCKR set, BSRR/ODR tricks are not relevant here; MODER write is the direct configuration path.
- Compiles cleanly with `-Wall -Wextra` for `-mcpu=cortex-m4 -mthumb -std=gnu11`.