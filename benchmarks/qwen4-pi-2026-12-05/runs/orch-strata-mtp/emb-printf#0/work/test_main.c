#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp);

int main(void)
{
    log_stats(4000000000u, 18446744073709551615ull, (size_t)123456, (int16_t)-32768);
    log_stats(0, 0, 0, 0);
    return 0;
}