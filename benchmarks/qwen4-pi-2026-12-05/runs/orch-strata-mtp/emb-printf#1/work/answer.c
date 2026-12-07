#include "board.h"

/* Prints all four values on one line. Uses <inttypes.h> format macros so the
 * format matches the real underlying type on every ABI (e.g. uint32_t is
 * 'unsigned long' on arm-none-eabi but 'unsigned int' on x86_64 Linux;
 * uint64_t is 'unsigned long long' on ARM but 'unsigned long' on x86_64). */
void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}