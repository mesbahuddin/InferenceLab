# Explanation

`log_stats` prints the four values on one line using the `inttypes.h` portable format macros (already pulled in via `board.h`):

- `PRIu32` for `uint32_t count`
- `PRIu64` for `uint64_t bytes`
- `PRIuPTR` for `size_t len` (handles 32-bit on ARM and 64-bit on Linux)
- `PRId16` for `int16_t temp`

Plain `%u`/`%d`/`%zu` would mismatch on newlib's 32-bit `uint64_t`/`int16_t` and on the 64-bit host, so the `PRI*` macros are used instead. Verified warning-free (`-Wall -Wextra`) with `arm-none-eabi-gcc` (`-mcpu=cortex-m4 -mthumb -std=gnu11`) and the host compiler.
