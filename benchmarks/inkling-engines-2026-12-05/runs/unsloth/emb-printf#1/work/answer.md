# answer.md

## Approach

`answer.c` implements `log_stats` using the `<inttypes.h>` macros from `board.h`
instead of hard-coded format specifiers:

```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

- `PRIu32` / `PRId16` / `PRId32` are exact-width macros (`"u"` / `"hd"` on both
  targets), so the conversions match the actual integer types — no surprises
  from `int`/`long` width differences.
- `PRIu64` expands to `"llu"` / `"ull"` style conversions that newlib and glibc
  both support on ARM (32-bit) and Linux (64-bit).
- `%zu` is the C99-standard conversion for `size_t`, correct on 32-bit (where
  `size_t` is 32-bit) and 64-bit (where it is 64-bit).
- `int16_t` is promoted to `int` in the variadic call; `%hd` (what `PRId16`
  expands to) expects an `int` after promotion, so `-Wformat` stays clean on
  both toolchains.

## Verification

- ARM (newlib), the target check from the task:
  `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o` — compiles with no warnings.
- 64-bit Linux (gcc 15.2.0 via WSL): compiles warning-free with
  `-std=gnu11 -Wall -Wextra`, and a runtime test prints correct values, e.g.
  `count=4294967295 bytes=18446744073709551615 len=16 temp=-32768`.
