#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp);

/* Compile-time checks of the widths/types answer.c relies on (host side).
 * uint64_t may be unsigned long (LP64) or unsigned long long (ILP32),
 * which is exactly why answer.c uses PRIu64 instead of %lu. */
_Static_assert(sizeof(uint32_t) == 4, "uint32_t must be 32-bit");
_Static_assert(sizeof(uint64_t) == 8, "uint64_t must be 64-bit");
/* No assert that sizeof(size_t) == sizeof(uintptr_t): the C standard does
 * not tie them together, and answer.c prints size_t with %zu (no cast). */
#if __SIZEOF_LONG__ == 4
_Static_assert(sizeof(unsigned long long) == 8, "no 64-bit type on ILP32");
#endif

int main(void)
{
    log_stats(UINT32_MAX, UINT64_MAX, SIZE_MAX, INT16_MIN);
    log_stats(0, 0, 0, -1);
    log_stats(123, 456789ULL, 42, 12345);
    return 0;
}