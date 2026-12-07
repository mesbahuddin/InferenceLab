# Why these format specifiers are portable

- `uint32_t` -> `PRIu32` (from `<inttypes.h>`): the underlying type of
  `uint32_t` differs between ABIs (e.g. `unsigned int` vs `unsigned long`),
  so a literal specifier like `%u` or `%lu` may not match. The `PRIu32` macro
  expands to the correct string for the target and is checked by
  `-Wformat=2`.
- `uint64_t` -> `PRIu64`: same reason. It is `"llu"` on 32-bit ARM newlib
  and `"lu"` on 64-bit Linux/glibc; the macro hides that difference.
- `size_t` -> `%zu`: `%zu` is the standard C99 conversion for `size_t`
  (supported by both newlib and glibc), avoiding a lossy cast to `unsigned`.
- `int16_t` -> `%d`: default integer promotions convert `int16_t` to `int`
  when passed through `...`, so `%d` receives an exact `int` value. No cast
  is needed and nothing is truncated.

Note: per C99, the `PRI*` macros expand to the *length/conversion part only*
(e.g. `"lu"`, `"llu"` on ARM newlib) without a leading `%`, so the format
string supplies it: `"%" PRIu32`. (On some toolchains the macro includes the
`%`, but newlib/glibc do not; supplying it explicitly is portable.)

All arguments are passed at their natural types with no casts, so no value
can be truncated on either platform, and every specifier is verified by the
compiler via `-Wformat=2`.