# Chosen format specifiers for `log_stats`

| Argument  | Type      | Specifier      | Why |
|-----------|-----------|----------------|-----|
| `count`   | `uint32_t` | `%" PRIu32`    | The underlying type of `uint32_t` differs per target (`unsigned long` on 32-bit ARM newlib, `unsigned int` on 64-bit glibc). The `PRIu32` macro from `<inttypes.h>` (already included by `board.h`) expands to the correct conversion on each target, so no cast and no warning. Note the `%` must be supplied in the string literal, since the macro expands only to `u`/`lu`-style text without it. |
| `bytes`   | `uint64_t` | `%" PRIu64`    | Same reasoning; `PRIu64` expands to `llu`/`lu` appropriately per target. |
| `len`     | `size_t`   | `%zu`          | `%zu` is the standard C99 conversion for `size_t` and is universally correct on both targets (no macro needed). |
| `temp`    | `int16_t`  | `%d`           | `int16_t` undergoes default integer promotion to `int` when passed through the variadic `printf`, so `%d` matches exactly and prints negative values (e.g. `-40`) correctly on every target. |

The final result is a single `printf` call producing one line, e.g.:

```
count=4294967295 bytes=18446744073709551615 len=123 temp=-40
```

## Caveat: newlib-nano

The `printf` above is correct, and compiles warning-free, against full newlib and against glibc. It is **not** automatically correct on a typical STM32/Cortex-M build, however:

- STM32 toolchains normally link against **newlib-nano** (`--specs=nano.specs`), the size-optimised C library shipped with `arm-none-eabi-gcc`. newlib-nano's `printf` is built *without* `long long` support by default.
- With that configuration, a 64-bit conversion such as `PRIu64` (`"llu"`) is **not** diagnosed: the compiler has no way to know which library implementation will be linked at build time, so `-Wall -Wextra -Wformat=2` stay silent. The call is well-formed; only the runtime output is wrong (the `bytes` field prints a truncated/garbage value while the rest of the line is fine).

So the warning-free ARM compile below verifies the *format/portability* of the code, not the runtime behaviour of a nano-linked image. On a newlib-nano target you must additionally do one of:

1. **Link full newlib instead of nano** — drop `--specs=nano.specs` (i.e. link plain `newlib`), which has full `%llu` support. Cost: noticeably larger `printf` and Flash footprint.
2. **Enable 64-bit support in nano** — there is no link flag that switches this on after the fact; the library itself has to be built with long-long IO (`--enable-newlib-io-long-long` when configuring newlib, with `--enable-newlib-io-c99-formats` as well if you also want `%zu`/`%PRIx64`). Only useful if you control the C library build; a stock STM32CubeCLT `arm-none-eabi-gcc` does not offer it as a spec option.
3. **Avoid the 64-bit conversion entirely** — print the `uint64_t` in pieces that the tiny formatter definitely handles, e.g. split the value into high/low 32-bit halves and emit them as two `%" PRIu32` fields (or as `hi`/`lo`), or hand-roll a small decimal printer / use a lightweight formatter such as `mpaland`'s `printf`-style routine.

Also note the related nano restriction that has no bearing on this line: floating-point `%f` conversions are excluded from newlib-nano unless the linker is given `-u _printf_float`.

## Verification performed

- **ARM:** `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Wformat=2 -Iinclude -c answer.c` — zero warnings.
- **Host (WSL):** `gcc 15.2.0 (Ubuntu 15.2.0-16ubuntu1)` with the same flags plus a separate test `main` calling `log_stats(4294967295u, 18446744073709551615ull, (size_t)123, -40)` — zero warnings, output as shown above. Native Windows `gcc` was not installed, so WSL gcc was used.