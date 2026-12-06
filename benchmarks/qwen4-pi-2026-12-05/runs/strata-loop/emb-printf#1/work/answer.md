# Explanation

`log_stats` prints all four values on one line using portable format macros:

- `PRIu32` for `uint32_t`, `PRIu64` for `uint64_t`, `PRId16` for `int16_t` —
  from `<inttypes.h>` (already included by `board.h`). These expand to the
  correct conversion strings on each platform, so there is no dependence on
  whether `unsigned long` is 32- or 64-bit.
- `%zu` for `size_t`, which is standard C99 and supported by both newlib and
  glibc.

Verified to compile warning-free with `-Wall -Wextra -Wformat=2` for
`arm-none-eabi-gcc` (Cortex-M4, newlib). No host compiler was available in
this environment for a 64-bit Linux check, but the inttypes/priority macros
make the code portable by design.