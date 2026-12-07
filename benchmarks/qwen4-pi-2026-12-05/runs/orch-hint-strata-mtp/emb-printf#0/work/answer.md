# Format specifier choices for `log_stats`

`include/board.h` already includes `<stdint.h>`, `<stddef.h>`, `<stdio.h>` and
`<inttypes.h>`, so `printf` and the `PRI*` macros are available with no extra
includes. The four arguments each need a conversion that matches their *actual*
typedef on **both** targets, because the widths differ:

| Type | arm-none-eabi (newlib, 32-bit) | x86-64 Linux (glibc, LP64) | Specifier used |
|------|-------------------------------|---------------------------|----------------|
| `uint32_t count` | `long unsigned int` | `unsigned int` | `"%" PRIu32` → `%lu` / `%u` |
| `uint64_t bytes` | `long long unsigned int` | `unsigned long` | `"%" PRIu64` → `%llu` / `%lu` |
| `size_t len` | `unsigned int` (`__SIZE_TYPE__`) | `unsigned long` | `%zu` |
| `int16_t temp` | `short int` | `short int` | `"%" PRId16` → `%hd` |

## Reasoning per argument

- **`uint32_t` → `PRIu32`.** There is no single literal specifier that is right
  on both platforms: on 32-bit ARM `uint32_t` is `long unsigned int` (so `%u`
  would be a type mismatch and `-Wformat=2` complains), while on 64-bit Linux it
  is plain `unsigned int` (so `%lu` would be wrong). `PRIu32` is defined by
  `<inttypes.h>` per target and expands to exactly the right length modifier, so
  the full 32-bit value is printed with no truncation.
- **`uint64_t` → `PRIu64`.** Same story, and more visibly: it is `long long` on
  ARM but `long` on x86-64 Linux. `PRIu64` yields `%llu` / `%lu` respectively,
  so all 64 bits are printed. (A common bug is `%lld`/`%lu` hard-coded, or
  casting a 64-bit value to `unsigned`/`size_t`, which silently truncates.)
- **`size_t` → `%zu`.** The C99 `z` length modifier is *defined* to mean
  `size_t`, so it is correct by construction on any conforming target (both
  newlib and glibc implement it). No cast to `unsigned long`/`unsigned long long`
  is needed, which keeps the code portable to targets where those are wider or
  narrower than `size_t`.
- **`int16_t` → `PRId16` (`%hd`).** `int16_t` is always exactly `short`. The `h`
  length modifier selects the 16-bit conversion, which also correctly describes
  the value after default integer promotion to `int` — passing a promoted
  `int` to `%hd` is well defined and GCC does not warn. `PRId16` states the
  intent (a signed 16-bit value) instead of hiding it behind `%d`.

## Notes

- The `PRI*` macros contain **no** `%`: they are only the length/conversion
  suffixes (`"lu"`, `"llu"`, `"hd"`, …). The conversion character `%` must be
  written by the caller (`"%" PRIu32`). Omitting it produces a format string
  with no conversion at all and triggers `too many arguments for format`.
- No casts are used at all, so no information can be lost.
- Everything is emitted on a single line terminated by `\n`.

Resulting format string:

- 32-bit ARM/newlib: `count=%lu bytes=%llu len=%zu temp=hd\n`
- 64-bit Linux/glibc: `count=%u bytes=%lu len=%zu temp=hd\n`

## Verification

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Wformat=2 -Iinclude -c answer.c -o answer.o
```

→ zero warnings, zero errors (also clean with `-O2 -Wpedantic`).
No host `gcc`/`clang` is installed in this environment, so the glibc side was
validated by compiling an equivalent snippet with a `__attribute__((format(printf,1,2)))`
`printf` declaration and glibc LP64 typedefs/`PRI*` expansions — also zero
warnings.