#include "board.h"

/*
 * Portable, warning-free printing of one uint32_t, one uint64_t, one size_t
 * and one int16_t on a single line.
 *
 * The concrete types differ between targets:
 *   - 32-bit ARM (ILP32): uint32_t = `unsigned long` (32-bit),
 *     uint64_t = `unsigned long long` (64-bit), size_t = `unsigned int`.
 *   - 64-bit Linux (LP64): uint32_t = `unsigned int`,
 *     uint64_t = size_t = `unsigned long`.
 *
 * Therefore NO single printf conversion like %lu can be correct for both
 * targets: casting uint64_t to `unsigned long` would silently truncate to
 * 32 bits on ILP32 (UINT64_MAX would print as 4294967295).
 *
 * The portable fix uses the C99 conversions whose types match exactly:
 *   - PRIu32 for uint32_t
 *   - PRIu64 for uint64_t
 *   - %zu for size_t (the C99 conversion whose argument type IS size_t;
 *     no cast needed — the C standard does not tie size_t and uintptr_t
 *     to the same width, and uintptr_t is optional, so PRIuPTR with a
 *     cast would be unjustified)
 *   - PRId16 for int16_t (it promotes to int in the variadic call).
 * Each expands to exactly the conversion matching the argument type on the
 * target in use, so -Wformat=2 is clean and every value prints exactly.
 *
 * Caveat (verified against the STM32CubeCLT 1.22.0 install): its
 * newlib-nano is configured with _WANT_IO_LONG_LONG and
 * _WANT_IO_C99_FORMATS undefined (see include/newlib-nano/newlib.h),
 * so with --specs=nano.specs neither the `ll` modifier (PRIu64) nor `z`
 * (%zu) is honored by printf at runtime. Linking full newlib (dropping
 * nano.specs) fixes both. See answer.md.
 */
void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("%" PRIu32 " %" PRIu64 " %zu %" PRId16 "\n",
           count,
           bytes,
           len,
           (int)temp);
}