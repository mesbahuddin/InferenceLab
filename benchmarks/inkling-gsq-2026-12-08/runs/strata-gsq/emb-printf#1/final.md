Done. Deliverables in `F:/InferenceLab/benchmarks/inkling-gsq-2026-12-08/runs/strata-gsq/emb-printf#1/work`:

- **`answer.c`** — `log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)` prints one line via `printf`, using `inttypes.h` macros (`PRIu32`, `PRIu64`, `PRIuPTR`, `PRId16`) so formats match each type on both ARM (newlib) and 64-bit Linux.
- **`answer.md`** — short explanation.

Verified:
- ARM: `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` — clean compile.
- Host x86-64 gcc with `-Wall -Wextra` — clean compile, and a test program printed correct values (e.g. `count=42 bytes=123456789012345 len=123456789 temp=-17`, plus extremes: `4294967295`, `18446744073709551615`, `-32768`).