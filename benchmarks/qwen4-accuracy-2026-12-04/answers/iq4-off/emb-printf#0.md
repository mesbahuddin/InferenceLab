```c
#include <stdint.h>
#include <stddef.h>
#include <inttypes.h>

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("%" PRIu32 " %" PRIu64 " %zu %" PRId16 "\n",
           count, bytes, len, temp);
}
```

**Why this is portable and warning-free:**

| Argument | Type | Format macro | Reason |
|----------|------|-------------|--------|
| `count` | `uint32_t` | `PRIu32` | Expands to `"lu"` on 32-bit ARM (where `uint32_t` is `unsigned long`) and to `"u"` on 64-bit Linux (where it's `unsigned int`). |
| `bytes` | `uint64_t` | `PRIu64` | Expands to `"llu"` on 32-bit ARM (where `long long` is needed) and to `"lu"` on 64-bit Linux. |
| `len` | `size_t` | `%zu` | Standard C99 conversion for `size_t`; correct on both platforms. |
| `temp` | `int16_t` | `PRId16` | `int16_t` is promoted to `int` via default argument promotion, and `PRId16` expands to the correct specifier for `int` on both platforms. |

Using the `PRI*` macros from `<inttypes.h>` ensures the format string always matches the actual underlying type, eliminating `-Wformat` warnings regardless of the platform's integer width layout.