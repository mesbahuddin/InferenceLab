Done. The task is complete.

## Summary

I wrote `answer.c` implementing `log_stats` that prints all four values on one line, correct and warning-free on both targets.

**The key insight:** the `inttypes.h` macros (`PRIu32`, `PRIu64`, `PRId16`) expand to *only the length modifier* (`"l"`, `"ll"`, `"h"`), not the full conversion specifier. Each must be prefixed with a literal `%`:

```c
printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
       count, bytes, len, temp);
```

This handles the width differences automatically:
- `uint32_t` → `%lu` on ARM (`unsigned long`), `%u` on Linux (`unsigned int`)
- `uint64_t` → `%llu` on ARM, `%lu` on Linux
- `size_t` → `%zu` (C99, supported by both)
- `int16_t` → `%hd` (promoted to `int`)

**A subtle bug I caught and fixed:** my first attempt wrote `"count=" PRIu32` (missing the `%`). That expands to the literal text `count=lu` — the `l`/`u` become plain characters, the real specifiers shift, and both compilers emit `-Wformat`/`-Wformat-extra-args` warnings. Adding the `%` fixes it.

**Verification:**
- ARM (`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`): clean, no warnings.
- Linux 64-bit (`gcc -std=gnu11 -Wall -Wextra`): clean, no warnings.
- Runtime check with edge values (max uint32, max uint64, size_t, min int16) prints all four correctly on one line.

Files delivered: `answer.c` and `answer.md` (explanation).