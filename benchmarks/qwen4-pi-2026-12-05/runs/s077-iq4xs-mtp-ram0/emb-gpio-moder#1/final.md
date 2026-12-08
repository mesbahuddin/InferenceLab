Done. 

- **`answer.c`** — `pa5_output()` reads `GPIOA->MODER`, clears bits [11:10] (PA5's 2-bit field), sets them to `01` (general-purpose output), and writes back, so no other pin's mode is changed.
- **`answer.md`** — brief explanation.
- Verified: compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude`.