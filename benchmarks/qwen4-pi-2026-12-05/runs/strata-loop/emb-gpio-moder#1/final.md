Done.

- **`answer.c`** — `pa5_output()` performs a read-modify-write on `GPIOA->MODER`, clearing only bits [11:10] (PA5's 2-bit field) and writing `01` for general-purpose output, leaving all other pins' modes unchanged.
- **`answer.md`** — brief explanation of the MODER field layout and the RMW approach.
- Verified: compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (no warnings).