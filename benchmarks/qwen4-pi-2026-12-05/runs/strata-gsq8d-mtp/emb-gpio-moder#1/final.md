Done.

**`answer.c`** implements `pa5_output(void)`:
- Reads `GPIOA->MODER`, clears PA5's 2-bit field (bits 11:10), sets it to `01` (general-purpose output), writes it back — so no other pin's mode is affected.

**Verification:** compiled successfully with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, no warnings), and `answer.md` explains the MODER field layout.