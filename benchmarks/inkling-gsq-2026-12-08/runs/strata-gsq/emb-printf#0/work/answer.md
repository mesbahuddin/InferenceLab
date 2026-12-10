# log_stats

`answer.c` prints `count`, `bytes`, `len`, and `temp` on one line using
`printf` with exact width-safe format specifiers:

- `uint32_t count` -> `%" PRIu32 "` (matches `PRIu32` on both targets)
- `uint64_t bytes` -> `%" PRIu64 "` (no `%llu`/`%lu` platform assumption)
- `size_t len` -> `%" PRIdPTR "` with a cast to `intptr_t` (correct on 32-bit ARM
  and 64-bit Linux)
- `int16_t temp` -> `%d` with a cast to `int` (it promotes to `int` anyway)

Using `inttypes.h` macros keeps the `-Wformat` checks happy on 32-bit newlib and
64-bit glibc/Linux, and passing explicit casts avoids any signed/unsigned mismatch.
Verified warning-free with `-Wall -Wextra` for `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11` and with host gcc, and a runtime smoke test prints the expected line.
