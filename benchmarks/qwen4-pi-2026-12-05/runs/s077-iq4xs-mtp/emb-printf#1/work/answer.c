#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    /*
     * The widths of the integer types differ between the two targets:
     *   - 32-bit ARM (newlib): uint32_t = unsigned long, uint64_t = unsigned long long,
     *                          size_t = unsigned int
     *   - 64-bit Linux (glibc): uint32_t = unsigned int, uint64_t = unsigned long,
     *                           size_t = unsigned long
     * So no fixed printf conversion specifier is portable for these types.
     *
     * The portable fix is to widen everything to uintmax_t / intmax_t (which are
     * present on every target and have a known format macro in <inttypes.h>) and
     * print with PRIuMAX / PRIdMAX.
     */
    printf("count=%" PRIuMAX " bytes=%" PRIuMAX " len=%" PRIuMAX " temp=%" PRIdMAX "\n",
           (uintmax_t)count,
           (uintmax_t)bytes,
           (uintmax_t)len,
           (intmax_t)temp);
}
