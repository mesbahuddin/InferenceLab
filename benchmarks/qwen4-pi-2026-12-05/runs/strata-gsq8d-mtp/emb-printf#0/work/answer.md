# Explanation

The function uses standard C99 format specifiers that work identically on 32-bit ARM (newlib) and 64-bit Linux:

- **`PRIu32`** — portable macro for `uint32_t` (expands to `"u"` on both targets, but is correct by definition on any platform).
- **`PRIu64`** — portable macro for `uint64_t`. On 32-bit ARM this expands to `"llu"` (`unsigned long long`), on 64-bit Linux it expands to `"lu"` (`unsigned long`). Using the macro avoids mismatched warnings.
- **`%zu`** — standard C99 format specifier for `size_t` (32-bit on ARM, 64-bit on Linux).
- **`PRId16`** — portable macro for `int16_t`. Even though `int16_t` promotes to `int` in varargs, the macro ensures correctness.

All four macros are defined in `<inttypes.h>`, which is included via `board.h`.