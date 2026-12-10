#include "board.h"

/*
 * Convert a uint64_t to decimal text without relying on printf's %llu.
 * newlib-nano (--specs=nano.specs, the STM32CubeIDE default) is built
 * without long long support, so "%" PRIu64 would print garbage there.
 * buf must hold at least 21 bytes (20 digits + NUL).
 */
static const char *u64_to_dec(uint64_t v, char buf[21])
{
    char *p = &buf[20];
    *p = '\0';
    do {
        *--p = (char)('0' + (unsigned)(v % 10u));
        v /= 10u;
    } while (v != 0u);
    return p;
}

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    char bytes_str[21];

    /*
     * count: uint32_t is 'unsigned long' on arm-none-eabi but 'unsigned int'
     *        on x86-64 Linux, so use the PRIu32 macro instead of %u / %lu.
     * bytes: formatted by hand (see above); printed with %s.
     * len:   cast to unsigned long and printed with %lu. size_t fits in
     *        unsigned long on both targets, and %lu works on newlib-nano
     *        (unlike %zu, which nano does not reliably support).
     * temp:  int16_t is promoted to int when passed to a variadic function,
     *        so %d is the exact matching specifier (same as PRId16).
     */
    printf("count=%" PRIu32 " bytes=%s len=%lu temp=%d\n",
           count,
           u64_to_dec(bytes, bytes_str),
           (unsigned long)len,
           (int)temp);
}
