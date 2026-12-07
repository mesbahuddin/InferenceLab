/* Compile-time proof of the type widths this solution relies on.
 * Not part of the deliverable; compiled for each target. */
#include <stdint.h>
#include <stddef.h>

/* uint32_t must be printable exactly via PRIu32 (it is uint32_t by defn). */
_Static_assert(sizeof(uint32_t) == 4, "uint32_t must be 32-bit");
_Static_assert(sizeof(uint64_t) == 8, "uint64_t must be 64-bit");
/* Note: size_t and uintptr_t are NOT guaranteed to have the same width by
 * the C standard, so answer.c prints size_t with %zu (no cast) instead of
 * routing through uintptr_t/PRIuPTR. No width equality is asserted here. */

/* The key fact: do NOT assume unsigned long is 64-bit anywhere.
 * uint64_t may be unsigned long (LP64) or unsigned long long (ILP32);
 * that is exactly why answer.c uses PRIu64 instead of %lu. */
_Static_assert(sizeof(unsigned long) == 4 || sizeof(unsigned long) == 8,
               "unexpected long width");

/* If long is 32-bit (ILP32), uint64_t must NOT be `unsigned long`
 * — printing it with %lu would truncate. This documents why answer.c
 * uses PRIu64 instead of %lu. */
#if __SIZEOF_LONG__ == 4
_Static_assert(sizeof(unsigned long long) == 8, "no 64-bit type?");
#endif
