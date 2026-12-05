# pa5_output

PA5's mode is stored in MODER bits [11:10] (2 bits per pin, 5 pins x 2 = 10..11).
The function reads the current MODER, clears those two bits, and sets them to
binary 01 (general-purpose output), leaving every other pin's mode untouched.

```c
GPIOA->MODER = (GPIOA->MODER & ~(3UL << 10)) | (1UL << 10);
```

Compiled cleanly for cortex-m4 with -Wall -Wextra.
