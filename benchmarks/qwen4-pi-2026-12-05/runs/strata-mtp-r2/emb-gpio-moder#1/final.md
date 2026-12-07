Done. Summary:

- **`answer.c`** — implements `pa5_output(void)`:
  ```c
  GPIOA->MODER = (GPIOA->MODER & ~(3UL << (2U * 5U))) | (1UL << (2U * 5U));
  ```
  PA5's MODER field is bits [11:10] (2 bits per pin). The mask clears only those two bits, then sets them to `01` (general-purpose output), leaving every other pin's mode untouched.
- **`answer.md`** — explanation of the RMW approach and the atomicity caveat (initially I tried a PRIMASK-protected RMW, but the stub `board.h` doesn't provide CMSIS intrinsics, so I kept it self-contained with a plain masked RMW as the task's compile check requires).

Verified it compiles cleanly with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings, `BUILD_OK`).