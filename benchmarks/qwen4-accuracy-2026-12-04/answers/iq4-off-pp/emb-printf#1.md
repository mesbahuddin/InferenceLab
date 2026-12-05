```c
#include <stdint.h>
#include <stddef.h>
#include <inttypes.h>

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

**Why this works on both platforms:**

| Specifier | Type | 32-bit ARM (newlib) | 64-bit Linux |
|-----------|------|---------------------|---------------|
| `PRIu32` | `uint32_t` | expands to `"u"` | expands to `"u"` |
| `PRIu64` | `uint64_t` | expands to `"llu"` | expands to `"lu"` |
| `%zu` | `size_t` | expands to `"u"` | expands to `"lu"` |
| `PRId16` | `int16_t` | expands to `"hd"` or `"d"` (promoted to `int`) | same |

The `<inttypes.h>` macros guarantee the correct format string for each fixed-width type regardless of platform, eliminating `-Wformat` warnings. `%zu` is the standard specifier for `size_t` and likewise adapts automatically.