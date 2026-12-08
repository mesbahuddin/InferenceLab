Done.

**Files written**
- `answer.c` — the implementation
- `answer.md` — explanation

**Key point:** `uint32_t`/`uint64_t`/`size_t` map to different underlying types on the two targets (ARM newlib: `unsigned long`, `unsigned long long`, `unsigned int`; 64-bit Linux: `unsigned int`, `unsigned long`, `unsigned long`), so no fixed specifier like `%lu`/`%llu` is portable. The code widens all four arguments to `uintmax_t`/`intmax_t` and prints with `PRIuMAX`/`PRIdMAX` from `<inttypes.h>` (already included by `board.h`).

**Verification**
- `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude` → clean
- host `gcc -std=gnu11 -Wall -Wextra -Wformat=2` → clean, runs as `count=7 bytes=1234567890123 len=42 temp=-1234`