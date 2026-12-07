# Portable printf formatting across ARM and x86-64

The format specifiers used in `log_stats` are chosen so the code compiles with
zero warnings under `-Wall -Wextra -Wformat=2` on both arm-none-eabi (STM32)
and x86-64 Linux hosts.

## uint32_t — use `PRIu32`
`uint32_t` is `unsigned long` on arm-none-eabi but `unsigned int` on x86-64
Linux. A hardcoded `%u` or `%lu` therefore triggers a `-Wformat` warning on
one of the two targets. The `PRIu32` macro from `<inttypes.h>` expands to the
correct specifier for each platform, so `"%" PRIu32` works everywhere.

## uint64_t — manual conversion, not `PRIu64`
Per C99, `"%" PRIu64` is the correct specifier. However, newlib-nano
(`--specs=nano.specs`, the default in many STM32/CubeMX projects) builds a
printf without `long long` support, so `%llu` / `PRIu64` silently prints
garbage. To stay safe on both, the value is converted to a decimal string by
hand (`u64_to_dec`) and printed with `%s`. If the project links full newlib
(not the nano variant), `"%" PRIu64` is a fine alternative.

## size_t — cast to `unsigned long`, use `%lu`
`%zu` is the standard C99 specifier for `size_t`, but newlib-nano lacks the
`z` length modifier. Casting to `unsigned long` and using `%lu` is correct on
both targets: `size_t` is 32-bit on ARM (same width as `unsigned long`) and
64-bit `unsigned long` on LP64 Linux, so the cast never truncates.

## int16_t — promote to `int`, use `%d`
Default argument promotions convert `int16_t` to `int` when passed through
varargs, so casting to `int` and using `%d` is exactly right. (`PRId16` also
expands to `"d"` on both targets, so it is equivalent.)