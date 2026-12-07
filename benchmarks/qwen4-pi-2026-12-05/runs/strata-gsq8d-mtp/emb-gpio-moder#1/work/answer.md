# PA5 general-purpose output

The STM32 GPIO MODER register holds 2 bits per pin: `2*N` and `2*N+1` select the
mode for pin N (`00` input, `01` output, `10` alternate, `11` analog). For PA5,
that is bits 11:10.

To change only PA5 without disturbing the other 15 pins, do a read-modify-write:

1. Read `GPIOA->MODER`.
2. Clear the PA5 field: `&= ~(3UL << 10)`.
3. Set it to `01`: `|= (1UL << 10)`.
4. Write the result back.

All other pins' fields pass through unchanged. Compiles cleanly for
cortex-m4 with `-Wall -Wextra`.