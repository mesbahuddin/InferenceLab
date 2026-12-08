#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%" PRIuMAX " temp=%" PRId16 "\n",
           count, bytes, (uintmax_t)len, (int)temp);
}