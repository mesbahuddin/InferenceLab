# Explanation

On STM32F4, `GPIOA->MODER` has 2 bits per pin: pin *n* occupies bits `[2n+1 : 2n]`.
Mode values: `00` input, `01` general-purpose output, `10` alternate, `11` analog.

PA5 is pin 5, so its field is bits `[11:10]`. To set only PA5 to `01` without
disturbing other pins:

- Clear bits `[11:10]`: `MODER &= ~(3UL << 10)`
- Set PA5 field to `01`: `MODER |= (1UL << 10)`

Doing both in one read-modify-write on the `volatile` register (single 32-bit
store, no readback race within the function). The GPIOA clock is already on,
so a direct register write is safe.