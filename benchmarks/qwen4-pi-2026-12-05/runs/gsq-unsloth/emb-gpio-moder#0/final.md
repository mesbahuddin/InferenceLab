Done. Summary:

- **`answer.c`** — implements `pa5_output(void)`:
  ```c
  GPIOA->MODER = (GPIOA->MODER & ~(3UL << 10)) | (1UL << 10);
  ```
  PA5's mode field is MODER bits [11:10]; the read-modify-write clears just those two bits and writes `01` (general-purpose output), leaving every other pin's mode unchanged. One 32-bit volatile store keeps it a single atomic register write.
- **`answer.md`** — brief explanation of the bit layout and the RMW.
- Verified: compiles cleanly with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings) producing `answer.o`.