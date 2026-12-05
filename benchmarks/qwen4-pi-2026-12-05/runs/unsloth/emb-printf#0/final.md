Done. Delivered files:

- **`answer.c`** — `log_stats` uses `printf` with `PRIu32`, `PRIu64`, `%zu`, and `PRId16` (from `<inttypes.h>`, already included in `board.h`). These macros expand to the correct length modifiers per platform, so it's correct and warning-free on both 32-bit ARM (newlib) and 64-bit Linux.
- **`answer.md`** — brief explanation.

Verification: compiled cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude` (no warnings; `answer.o` produced). No host 64-bit compiler is available in this environment, but the `PRI*` macro approach is exactly what guarantees portability there.