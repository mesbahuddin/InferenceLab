# Explanation

`GPIOA->MODER` holds a 2-bit field per pin; PA5 uses bits 10-11 (5 * 2 = 10).
General-purpose output mode is field value `01`. The function clears only that
field and writes `01`, leaving all other pins' MODER bits (and every other
register) untouched.

```c
GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
```

Verified to compile with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`.
