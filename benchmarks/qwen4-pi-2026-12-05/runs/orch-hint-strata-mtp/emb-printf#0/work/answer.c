#include "board.h"

/*
 * Print all four values on one line.
 *
 * The inttypes.h PRI* macros are used for the fixed-width types because the
 * underlying typedef differs between the two targets:
 *
 *   arm-none-eabi (newlib):  uint32_t = long unsigned int, uint64_t = long long unsigned int
 *   x86-64 Linux  (glibc):   uint32_t = unsigned int,      uint64_t = long unsigned int
 *
 * PRId32/PRId64 expand to the length modifier matching the actual typedef on
 * each target, so the conversion is always exact (note the "%" must be
 * supplied by the caller: the PRI* macros themselves contain no conversion
 * prefix, they are only the length+conversion suffixes).
 * size_t uses the standard C99 'z' length, and int16_t uses PRId16 ('h'),
 * which also covers the default promotion of a 16-bit type to int.
 * No casts are needed, so nothing can be truncated.
 */
void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=" "%" PRIu32
           " bytes=" "%" PRIu64
           " len=%zu"
           " temp=" "%" PRId16 "\n",
           count, bytes, len, temp);
}