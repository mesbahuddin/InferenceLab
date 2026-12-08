# Explanation

On STM32F4, each `MODER` entry is 2 bits per pin: `00` input, `01` general-purpose
output, `10` alternate function, `11` analog. PA5 is pin 5, so its field is bits
[11:10] of `MODER`, and mode `01` means bit 10 set, bit 11 clear.

The read-modify-write in `answer.c`:

```c
GPIOA->MODER = (GPIOA->MODER & ~0xC00UL) | 0x400UL;
```

- `& ~0xC00UL` clears bits [11:10] (PA5's field), leaving every other pin's mode
  bits untouched.
- `| 0x400UL` writes `01` into that field, selecting general-purpose output for PA5
  only.