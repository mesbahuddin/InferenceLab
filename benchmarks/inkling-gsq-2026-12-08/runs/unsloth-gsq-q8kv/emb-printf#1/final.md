Done. `answer.c` prints all four values on one line using one `printf` with `<inttypes.h>` macros:

```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%" PRIuPTR " temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

Why this works on both targets:
- `PRIu32`/`PRId16`/`PRIu64` match the exact typedefs (ARM and Linux differ in size of `size_t` and long/long long), avoiding `-Wformat` mismatches.
- `PRIuPTR` is used for `size_t` (which is 32-bit on ARM, 64-bit on Linux).
- The values are passed directly (no casts), so varargs promotion stays correct.

Verified: compiles warning-free with the STM32 ARM gcc (`-Wall -Wextra`) and with host gcc, and a 64-bit runtime test prints `count=4294967295 bytes=18446744073709551615 len=1234567890 temp=-12345`. An explanation is in `answer.md`.