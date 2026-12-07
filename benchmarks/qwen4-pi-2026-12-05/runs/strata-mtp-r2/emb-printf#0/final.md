Done. Delivered:

- **`answer.c`** — `log_stats` uses the `<inttypes.h>` macros (`PRIu32`, `PRIu64`, `%zu`, `PRId16`), which resolve to the correct format specifiers on both 32-bit ARM newlib and 64-bit Linux glibc.
- **`answer.md`** — brief explanation.

Verified compilation with the provided ARM toolchain (`-mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`): clean, no warnings. No host x86/Linux compiler is available in this environment, but the inttypes macros are specifically designed to guarantee `-Wformat` correctness across both ABIs.