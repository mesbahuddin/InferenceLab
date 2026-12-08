Done. 

- **`answer.c`**: `pa5_output()` does a read-modify-write on `GPIOA->MODER`, clearing only bits [11:10] (PA5's 2-bit field) and setting them to `01` (output), leaving all other pins' mode bits untouched.
- **`answer.md`**: brief explanation.
- Verified: compiles cleanly with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings).