Done. Summary:

**`answer.c`**
```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

Key points:
- Uses `PRIu32` / `PRIu64` / `PRId16` from `<inttypes.h>` instead of hardcoded `%lu`/`%llu` — essential because newlib on 32-bit ARM treats `uint64_t` as `long long` while 64-bit Linux treats it as `long`.
- `%zu` for `size_t` is C99-standard and warning-free on both targets.
- **Verified**: compiles cleanly with the given `arm-none-eabi-gcc` command (`-Wall -Wextra`, zero warnings). No 64-bit compiler was available in this environment, but the macro-based approach is precisely the portable pattern for 64-bit Linux as well.

Also wrote `answer.md` with the explanation.