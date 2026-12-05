Done. Deliverables in the working folder:

- **`answer.c`** — `pa5_output(void)`:
  - Reads `GPIOA->MODER`, clears only bits 11:10 (`~(3UL << 10)`), sets them to `01` (`1UL << 10`), and writes back — all other pins' modes are preserved.
  - The read-modify-write is wrapped in a critical section (`CPSID i` with PRIMASK save/restore via inline asm, since `board.h` lacks CMSIS intrinsics) so an ISR/another task can't interleave and lose a MODER update; the final write is a single atomic 32-bit store.
- **`answer.md`** — brief explanation.

Verified it compiles cleanly for the target:

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
```

→ compiles with no warnings.