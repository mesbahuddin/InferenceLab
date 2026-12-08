# Explanation

`answer.c` implements `log_stats` using the C99 `PRI*` format macros from
`<inttypes.h>` (already included via `board.h`) so each argument matches its
exact width on both targets:

- `uint32_t` → `PRIu32`
- `uint64_t` → `PRIu64` (expands to `llu`/`lu` per target, avoiding mismatch
  warnings between 32-bit and 64-bit `long`)
- `size_t`   → `%zu` (portable on both newlib and glibc)
- `int16_t`  → `PRId16` with an explicit cast to `int`; `int16_t` promotes to
  `int` under default argument promotion, so the cast keeps the format and
  argument types in agreement.

Verified warning-free with `-Wall -Wextra` on both arm-none-eabi-gcc
(Cortex-M4) and gcc (64-bit Linux).