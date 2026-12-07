# answer.c

`log_stats` prints all four values on one line:

- `uint32_t`  → `%" PRIu32 "` (macro from `<inttypes.h>`)
- `uint64_t`  → `%" PRIu64 "`
- `size_t`    → `%zu` (standard C99/C11 length modifier; on 32-bit ARM and 64-bit Linux `size_t` is `unsigned int` vs `unsigned long`, and `%zu` matches both)
- `int16_t`   → `%d` — the value is promoted to `int` by the variadic-argument default promotions, so `%d` is correct.

Because the format specifiers are derived from the types (not hardcoded), the code is warning-free under `-Wall -Wextra` on both 32-bit ARM (newlib) and 64-bit Linux.