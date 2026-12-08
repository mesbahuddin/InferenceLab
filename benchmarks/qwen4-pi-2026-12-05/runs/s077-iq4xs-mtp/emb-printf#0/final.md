Done. `answer.c`:

```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

**Why it's portable:** the `PRI*` macros from `<inttypes.h>` expand to the correct length modifiers on each platform (e.g. `lu`/`llu`/`hd` on ARM newlib, `u`/`llu`/`hhd`-adjusted on Linux glibc), so `%PRIu32` and friends match the exact widths. `%zu` is the standard-conversion specifier for `size_t` on both.

**Verified:**
- Compiles warning-free with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (note: my first attempt failed because I wrote `PRIu32` without the leading `%` — the macros don't include it)
- Compiles warning-free with host gcc (Linux)
- Runtime test prints all four edge-case values correctly (`4294967295`, `18446744073709551615`, `12345`, `-32768`)