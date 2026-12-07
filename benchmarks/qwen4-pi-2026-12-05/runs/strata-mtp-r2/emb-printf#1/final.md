Done. Deliverables in this folder:

**`answer.c`**
```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

**`answer.md`** — explanation.

Key points:
- Uses `PRIu32`/`PRIu64`/`PRId16` from `<inttypes.h>` (already provided via `board.h`) instead of hardcoded `%u`/`%llu`/`%d` — these expand to the correct specifiers on both 32-bit ARM and 64-bit LP64 Linux.
- `%zu` for `size_t` is correct on both (32-bit on ARM, 64-bit on Linux).
- Verified: compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (ARM_OK). No host compiler was available in this environment to run the Linux check, but the macro-based approach is the standard cross-platform solution.