Done. 

- **`answer.c`** — `log_stats` uses `PRIu32`, `PRIu64`, `%zu`, and `PRId16` from `<inttypes.h>` (already provided by `board.h`), which expand to the correct specifiers per platform (e.g. `PRIu64` is `"llu"` on 32-bit ARM newlib, `"lu"` on 64-bit Linux).
- **`answer.md`** — brief explanation.

Both compiles pass warning-free with `-Wall -Wextra`:
- arm-none-eabi-gcc (cortex-m4): ✅
- Linux gcc: ✅