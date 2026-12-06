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

**`answer.md`** — explanation of the format specifiers.

Key portability points:
- `PRIu32` / `PRIu64` / `PRId16` (from `<inttypes.h>`, already pulled in by `board.h`) adapt to the target's integer widths; raw `%lu`/`%lld` would produce `-Wformat` warnings on 32-bit ARM.
- `%zu` is the standard `size_t` conversion.

Verified compilation for the target: `arm-none-eabi-gcc 14.3.1 -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` compiled with **zero warnings** (`answer.o` produced). No host (x86 Linux) compiler exists in this environment, but the specifiers above are correct by definition on both platforms.