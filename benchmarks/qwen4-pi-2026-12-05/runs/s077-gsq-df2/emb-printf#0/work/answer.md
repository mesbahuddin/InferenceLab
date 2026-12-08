# Explanation

`log_stats` prints all four values on one line using `printf`, and is
correct + warning-free on both 32-bit ARM (newlib) and 64-bit Linux.

## The portability trap

The four arguments have different widths on the two targets:

| Type      | 32-bit ARM (newlib)      | 64-bit Linux        |
|-----------|--------------------------|---------------------|
| `uint32_t`| `unsigned long` (32-bit) | `unsigned int`      |
| `uint64_t`| `unsigned long long`     | `unsigned long`     |
| `size_t`  | `unsigned int` (32-bit)  | `unsigned long`     |
| `int16_t` | `short`                  | `short`             |

Hard-coding `%u` / `%lu` / `%llu` would break on at least one target, so the
`<inttypes.h>` macros are required. They expand to the *length modifier only*
(`"l"`, `"ll"`, `"h"`, …), **not** the full conversion — so each one must be
prefixed with a literal `%`:

```c
printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n", ...);
```

- `PRIu32` → `"lu"` on ARM, `"u"` on Linux  → `%lu` / `%u`
- `PRIu64` → `"llu"` on ARM, `"lu"` on Linux → `%llu` / `%lu`
- `PRId16` → `"hd"` (int16_t is promoted to `int`, `%hd` is valid)
- `%zu`    → the C99 conversion for `size_t`, supported by both toolchains

## Common mistake

Writing `"count=" PRIu32` (no `%`) yields the literal text `count=lu` — the
`l`/`u` become plain characters and the real specifiers shift, producing
`-Wformat` / `-Wformat-extra-args` warnings. The `%` must sit between the
string literal and the macro.

## Verification

- ARM: `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c` → clean.
- Linux: `gcc -std=gnu11 -Wall -Wextra -Iinclude -c answer.c` → clean.
- Runtime check (max uint32, max uint64, size_t, min int16) prints all four
  values on one line correctly.