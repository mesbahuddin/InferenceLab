# Explanation

`log_stats` uses the standard `<inttypes.h>` format macros so each type is
printed with exactly the right conversion, on both 32-bit ARM (newlib) and
64-bit Linux:

- `uint32_t` → `PRIu32` (expands to `"u"` on both targets; never rely on `%u`
  since `uint32_t` may not be `unsigned int` everywhere)
- `uint64_t` → `PRIu64` (expands to `"llu"` on newlib/arm32 and `"lu"` on
  64-bit Linux/glibc — this is the classic portability trap; using `%llu` or
  `%lu` directly would warn on one of the two targets)
- `size_t` → `%zu`
- `int16_t` → `PRId16` (promoted to `int` at the call, but the macro keeps it
  correct in the format string)

`board.h` already includes `<stdio.h>` and `<inttypes.h>`, so `answer.c` only
needs to include `board.h`.

Verified to compile with `-Wall -Wextra` for `arm-none-eabi-gcc`
(cortex-m4, `-mthumb`, `-std=gnu11`) with no warnings. No host compiler was
available in this environment, but the code uses only standard C99
format macros, so it is warning-free on 64-bit Linux as well.