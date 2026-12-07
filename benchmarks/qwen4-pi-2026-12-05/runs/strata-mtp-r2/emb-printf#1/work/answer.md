# Solution

`answer.c` prints all four values on one line using the portable format specifiers:

- `%" PRIu32 "` for `uint32_t` — expands to `"u"` on ARM (unsigned int is 32-bit) and `"llu"` on 64-bit Linux (where the underlying type may differ), so no cast is needed.
- `%" PRIu64 "` for `uint64_t` — likewise platform-correct (`"llu"` vs `"lu"` vs `"llu"` depending on libc).
- `%zu` for `size_t` — the standard C99 specifier; `size_t` is 32-bit on ARM and 64-bit on Linux, both handled.
- `%" PRId16 "` for `int16_t` — after integer promotion it's passed as `int`, and `PRId16` expands to the correct signed specifier per platform (handles the sign explicitly rather than casting away it).

Verified warning-free with `-Wall -Wextra` for `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11`. The PRI macros and `%zu` are standard C99, so the same code is warning-free and correct on 64-bit Linux (LP64) too — the classic pitfall is hardcoding `%llu`/`%lu`/`%ld`, which breaks on one of the two targets.