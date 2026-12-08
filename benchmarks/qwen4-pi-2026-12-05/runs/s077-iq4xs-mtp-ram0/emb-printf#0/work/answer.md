# Solution

Uses the C99 format macros from `<inttypes.h>` so each argument gets a
portable, exact conversion specifier:

- `uint32_t` -> `PRIu32` (works even if `uint32_t` is `unsigned int` or `unsigned long`)
- `uint64_t` -> `PRIu64` (`"llu"` on 32-bit ARM, `"lu"` on 64-bit Linux)
- `size_t`   -> `%zu`
- `int16_t`  -> `PRId16` (promoted to `int`, so `%hd` would also work, but `PRId16` is explicit)

Verified to compile warning-free with `-Wall -Wextra` on both
arm-none-eabi-gcc (cortex-m4, newlib) and gcc on Linux.