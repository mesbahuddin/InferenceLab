# Explanation

The STM32 GPIO MODER register controls 2 bits per pin: pin N is in bits
`[2N+1 : 2N]` (value `00` = input, `01` = general-purpose output, `10` =
alternate function, `11` = analog).

PA5 therefore lives in MODER bits `[11:10]` (`2*5 = 10`, `2*5+1 = 11`).

`answer.c` does a read-modify-write:

```c
GPIOA->MODER = (GPIOA->MODER & ~mask) | (1UL << (2 * 5));
```

- `mask = 3 << 10` isolates bits 11:10.
- `GPIOA->MODER & ~mask` clears only PA5's 2 bits, preserving every other
  pin's mode.
- `| (1 << 10)` sets PA5's field to `01` (general-purpose output).

The field is `volatile`, so the read and write actually access the hardware
register, and only this one field of MODER is modified.