# answer.c

`log_stats` prints all four arguments on one line using the C99 `PRI*` macros
from `<inttypes.h>` (included via `board.h`), which expand to the correct
printf length modifiers on each platform:

- `count` (`uint32_t`)  -> `PRIu32` (`"lu"` on 32-bit ARM, `"u"` on 64-bit Linux)
- `bytes` (`uint64_t`)  -> `PRIu64` (`"llu"` on newlib/32-bit, `"lu"` on 64-bit Linux)
- `len` (`size_t`)      -> `%zu` (portable)
- `temp` (`int16_t`)    -> `PRId16` (promoted to `int`; still explicit and correct)

Using the macros avoids the classic portability trap of hardcoding `%llu` or `%lu`,
which would produce `-Wformat` warnings (or wrong output) on one of the targets.

Verified to compile warning-free with `-Wall -Wextra` using
arm-none-eabi-gcc for Cortex-M4.