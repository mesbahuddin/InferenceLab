# Solution

`answer.c` prints all four values on one line using the format macros from
`<inttypes.h>` (which `include/board.h` already includes):

- `PRIu32` for `uint32_t count`
- `PRIu64` for `uint64_t bytes`
- `%zu` (C99 standard) for `size_t len`
- `PRId16` for `int16_t temp`

Why this is portable:

- `%llu`/`%lu` are wrong on one platform or the other: on 32-bit newlib ARM,
  `uint64_t` is `unsigned long long` (needs `%llu`), while on 64-bit Linux
  it is `unsigned long` (needs `%lu`). `PRIu64` expands to the correct one
  on each target.
- Similarly `PRId16` handles `int16_t` (which promotes to `int`, but the
  macro keeps the conversion well-defined and warning-free).
- `%zu` is the standard C99 conversion for `size_t`.

Verified to compile with `-Wall -Wextra` (no warnings) using
arm-none-eabi-gcc for cortex-m4.