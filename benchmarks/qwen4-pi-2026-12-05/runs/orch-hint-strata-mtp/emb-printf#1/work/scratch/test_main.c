#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp);

int main(void)
{
    log_stats(4294967295u, 18446744073709551615ull, (size_t)123, -40);
    return 0;
}