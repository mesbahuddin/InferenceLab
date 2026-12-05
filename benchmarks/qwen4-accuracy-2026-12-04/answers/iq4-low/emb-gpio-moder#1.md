<thinking>
Standard read-modify-write with 2-bit field.

MODER for PA5: bits [11:10], value 01.
</thinking>

```c
void pa5_output(void)
{
    /* MODER for pin 5 occupies bits [11:10]; value 01 = general-purpose output.
       Read-modify-write so no other pin's mode is disturbed. */
    uint32_t reg  = GPIOA->MODER;
    uint32_t mask = 3UL << (2u * 5u);          /* 0x00000C00 */
    uint32_t val  = 1UL << (2u * 5u);          /* 0x00000400 */

    GPIOA->MODER = (reg & ~mask) | val;
}
```

Key points:

- `mask` clears only the two bits belonging to PA5; `val` writes the `01` (output) mode into that field.
- Because the operation is a read-modify-write of a `volatile uint32_t`, all 16 other pins keep whatever mode they already had.
- `MODER` is a single 32-bit register covering all 16 pins, so a single write handles PA5 with no other GPIO port touched.