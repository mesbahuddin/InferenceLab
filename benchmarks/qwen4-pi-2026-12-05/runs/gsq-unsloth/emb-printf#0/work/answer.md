# Explanation

`answer.c` prints all four values on one line using only portable, width-correct format specifiers:

```c
#include "board.h"

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%d\n",
           count, bytes, len, (int)temp);
}
```

Why each specifier is correct on both 32-bit ARM (newlib) and 64-bit Linux:

- **`count` (`uint32_t`)** — printed with `"%" PRIu32`. The macro from `<inttypes.h>` expands to `"u"` everywhere (`uint32_t` is `unsigned int` on both ABIs), but using the macro is guaranteed-correct by the standard.
- **`bytes` (`uint64_t`)** — printed with `"%" PRIu64`. This is the key portability point: on 32-bit ARM newlib `uint64_t` is `unsigned long long` (so `PRIu64` = `"llu"`), while on 64-bit Linux it is `unsigned long` (so `PRIu64` = `"lu"`). Hardcoding either `%llu` or `%lu` would produce a wrong/garbled value on one platform; the macro handles both.
- **`len` (`size_t`)** — printed with `%zu`, the standard C99 length modifier for `size_t`, supported by both newlib and glibc.
- **`temp` (`int16_t`)** — `int16_t` undergoes default integer promotion to `int` when passed through the variadic `printf`, so `%d` is correct; the explicit `(int)` cast makes the promotion explicit. (`PRId16` would also work.)

Verified with the target toolchain:

    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Werror -Iinclude -c answer.c

compiles cleanly with no warnings. `-Wall` enables `-Wformat`, so the compiler checked that each argument's type matches its conversion specifier.