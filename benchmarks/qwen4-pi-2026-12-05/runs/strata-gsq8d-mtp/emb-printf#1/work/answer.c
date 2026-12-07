#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    /* int16_t is promoted to int when passed through '...' */
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%d\n",
           count, bytes, len, temp);
}