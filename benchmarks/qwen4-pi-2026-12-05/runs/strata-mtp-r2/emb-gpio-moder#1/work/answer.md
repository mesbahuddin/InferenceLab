# Explanation

STM32 GPIO MODER assigns 2 bits per pin: pin *n* occupies bits [2n+1 : 2n],
with `00` = input, `01` = general-purpose output, `10` = alternate, `11` = analog.

For PA5, that's bits [11:10]. To set the mode to `01` without disturbing any
other pin, we must clear only those two bits and set them to `01`:

```c
GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2U * 5U))) | (1UL << (2U * 5U));
```

- `~(3UL << 10)` clears bits 11:10 only (all other bits pass through unchanged).
- `| (1UL << 10)` writes `01` into that field.

Writing `GPIOA->MODER |= ...` directly would not be valid (the read-modify-write
must not be split by other writers), and writing a whole-word constant would
clobber the other pins, so the masked RMW above is the correct approach.

Caveat: the RMW is not atomic. With the GPIO clock on and the call made at
init time (or with interrupts/other MODER writers blocked, e.g. a FreeRTOS
critical section), this is safe as written.