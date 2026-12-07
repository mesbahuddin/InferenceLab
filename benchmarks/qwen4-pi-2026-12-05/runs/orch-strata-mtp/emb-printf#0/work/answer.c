#include "board.h"

/* Convert a uint64_t to decimal without relying on printf's 64-bit support
   (newlib-nano's printf does not handle %llu / PRIu64 by default). */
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
    char buf[21];
    printf("count=%" PRIu32 " bytes=%s len=%lu temp=%d\n",
           count, u64_to_dec(bytes, buf), (unsigned long)len, (int)temp);
}