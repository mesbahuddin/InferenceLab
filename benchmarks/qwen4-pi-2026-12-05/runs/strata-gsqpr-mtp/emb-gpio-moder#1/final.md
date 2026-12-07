Done.

- **`answer.c`** — implements `pa5_output(void)` using a read-modify-write on `GPIOA->MODER`: clears bits `[11:10]` (PA5's 2-bit mode field) and writes `01` (general-purpose output), leaving all other pins untouched.
- **`answer.md`** — brief explanation of the MODER bit layout and the RMW approach.
- Verified it compiles cleanly with the given `arm-none-eabi-gcc` command (no warnings).