# answer.md

`log_stats` prints all four values on one line in a single `printf` call.

Portability: instead of guessing `%u`/`%llu` etc., it uses the `inttypes.h` macros, which expand to the correct conversion for each type on both ARM (newlib) and 64-bit Linux:

- `uint32_t` -> `PRIu32`
- `uint64_t` -> `PRIu64`
- `size_t`   -> `PRIuPTR` (widens/narrows correctly for 32- and 64-bit targets)
- `int16_t`  -> `PRId16`

Verified: compiles with `-Wall -Wextra` for cortex-m4/thumb (arm-none-eabi-gcc) and for 64-bit host gcc, and prints expected output for representative values (including boundary/extremes).
