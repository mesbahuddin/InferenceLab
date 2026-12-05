# answer.c

`log_stats` prints all four values on one line using the exact-width and
`size_t` format macros from `<inttypes.h>`:

- `%" PRIu32 "` for `uint32_t` — correct on 32-bit ARM newlib (unsigned int)
  and on 64-bit Linux, unlike `%u` which may warn or mismatch.
- `%" PRIu64 "` for `uint64_t` — expands to `%llu` on Linux and `%llu`/`%lld`
  variants on newlib, avoiding the classic `%lld`/`%I64` portability trap.
- `%zu` for `size_t` — valid for 32- and 64-bit sizes.
- `%" PRId16 "` for `int16_t` — promotes to `int`, so PRId16 (and PRId32)
  would both work; PRId16 documents intent.

Verified: compiles warning-free with `-Wall -Wextra` for cortex-m4 via
arm-none-eabi-gcc.