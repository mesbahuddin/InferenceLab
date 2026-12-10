# log_stats

`answer.c` implements `void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)`.

It prints all four values on a single line with one `printf`, using the `<inttypes.h>` macros (`PRIu32`, `PRIu64`, `PRIuPTR`, `PRId16`) from `board.h` so the format specifiers match the exact integer types on both 32-bit ARM (newlib) and 64-bit Linux. Plain `%u`/`%llu`/`%zu` would risk mismatched types on the ARM target and warning-free format checking is not guaranteed there. A trailing newline ends the line.

Verified with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` and with host gcc: both compile warning-free, and a 64-bit runtime check prints the expected values (including the maximum uint32/uint64 and a negative temp).
