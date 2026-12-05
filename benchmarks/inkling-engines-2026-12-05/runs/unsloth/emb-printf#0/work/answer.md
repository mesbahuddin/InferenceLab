# Solution

`answer.c` prints the four values with `printf` using width/signedness-safe
specifiers from `<inttypes.h>` (included via `board.h`) plus the standard `%zu`
for `size_t`:

- `uint32_t count` → `PRIu32`
- `uint64_t bytes` → `PRIu64`
- `size_t len` → `%zu` (correct width on 32-bit ARM and 64-bit Linux alike)
- `int16_t temp` → `PRId16`

Raw `%u` / `%ld` / `%d` would either mismatch the argument type (a `-Wformat`
warning, and wrong on 64-bit LP64 Linux where `size_t` is 64-bit) or mis-read
the value on 32-bit ARM, so the `PRI*` macros and `%zu` are required for
warning-free, correct output on both targets.

Verified warning-free with:

    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o

(No host 64-bit Linux gcc is available in this environment, but the specifiers
used are standard C forms that are correct for both ILP32 and LP64.)
