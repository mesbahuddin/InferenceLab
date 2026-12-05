#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp);

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    /*
     * Use the fixed-width format macros from <inttypes.h> so each argument is
     * printed with a conversion that matches its exact type on both targets:
     *
     *   32-bit ARM / newlib:  uint32_t = unsigned long,  size_t = unsigned int
     *   64-bit Linux / glibc: uint32_t = unsigned int,   size_t = unsigned long
     *
     * Plain specifiers such as "%u" or "%lu" are therefore wrong on one of the
     * two targets, while the PRI* macros expand to the right length modifier
     * for whichever target we build for.
     *
     * Notes:
     *  - The PRI* macros deliberately do NOT contain the '%'; it must be
     *    written by the caller ("%" PRIu32).
     *  - size_t has its own standard conversion, %zu, which is correct on both
     *    targets.
     *  - int16_t is promoted to int when passed; PRId16 expands to a
     *    "h"-length conversion ("hd"), which is exactly what printf wants for a
     *    promoted short integer, so no explicit cast is required.
     */
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}