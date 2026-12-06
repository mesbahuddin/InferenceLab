Done. Deliverables in the task folder:

**`answer.c`**
```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%d\n",
           count, bytes, len, (int)temp);
}
```

**Key portability points** (details in `answer.md`):
- `PRIu32` / `PRIu64` from `<inttypes.h>` — critical for `uint64_t`, which is `unsigned long long` on 32-bit ARM newlib but `unsigned long` on 64-bit Linux; hardcoding `%llu` or `%lu` would break on one platform.
- `%zu` for `size_t` (standard C99, supported by newlib and glibc).
- `%d` for `int16_t` — it promotes to `int` in variadic args (explicit cast added for clarity).

**Verification:** compiles warning-free with the required command (even with `-Werror` added):
```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Werror -Iinclude -c answer.c -o answer.o  → OK
```
`-Wall` enables `-Wformat`, so the compiler confirmed each argument matches its specifier. No x86 host compiler was available in this environment to also test the 64-bit side locally, but the inttypes macros make it portable by construction.