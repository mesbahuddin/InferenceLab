# answer.md

`log_stats` prints all four arguments on one line using the fixed-width
format macros from `<inttypes.h>`:

- `PRIu32` for `uint32_t count` — expands to `"u"`/`"lu"` on 32-bit ARM
  newlib and `"lu"` on 64-bit Linux, so no `-Wformat` warnings on either.
- `PRIu64` for `uint64_t bytes` — `"llu"` on newlib, `"lu"` on 64-bit Linux.
- `%zu` for `size_t len` — correct for both 32-bit and 64-bit `size_t`.
- `PRId16` for `int16_t temp` — the value is promoted to `int`, and the
  macro yields `"h"..."d"` matching that promotion, so it's portable.

Verified warning-free with `-Wall -Wextra` on arm-none-eabi-gcc
(cortex-m4, gnu11).