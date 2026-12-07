#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    /*
     * Portable across both targets:
     *  - count (uint32_t):  PRIu32 expands to the correct macro from <inttypes.h>
     *  - bytes (uint64_t):  PRIu64 likewise
     *  - len   (size_t):    %zu is the standard size_t conversion, always correct
     *  - temp  (int16_t):   promoted to int in the varargs call, so %d prints
     *                       negative values correctly on every target
     */
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%d\n",
           count, bytes, len, temp);
}