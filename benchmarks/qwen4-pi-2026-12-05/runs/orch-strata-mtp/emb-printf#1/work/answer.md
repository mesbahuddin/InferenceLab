# Explanation

## Why each specifier

- **`PRIu32` for `uint32_t`**: The underlying type differs by ABI — it is `unsigned long` on arm-none-eabi (newlib) but `unsigned int` on x86-64 Linux. Hard-coded `%u` or `%lu` therefore triggers a `-Wformat` warning on one of the two targets.
- **`PRIu64` for `uint64_t`**: Same problem at 64 bits — `unsigned long long` on ARM but `unsigned long` on x86-64 Linux, so neither `%llu` nor `%lu` is portable.
- **`%zu` for `size_t`**: A standard C99 length modifier that always matches `size_t` correctly on both targets; no macro needed.
- **`PRId16` for `int16_t`**: `int16_t` (and `int8_t`) are promoted to `int` by default argument promotion in the varargs call, so the correct conversion is `%d` — and `PRId16` expands to exactly `"d"`.

## Caveats

- **newlib-nano**: If the ARM build links newlib-nano (`--specs=nano.specs`), its `printf` does **not** support 64-bit (`%llu`/`%llu`) conversions — the nano variant is built without `long long` support, so `PRIu64` would silently print garbage. Either link full newlib, or print the `uint64_t` as two 32-bit halves (or convert to string manually). `%zu` is fine with full newlib (and with nano for values that fit, but be cautious on 64-bit targets).
- **Bare metal**: `printf` needs a `_write` retarget (e.g. via semihosting or UART) for its output to actually go anywhere on a bare-metal target.