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

| Type | Format macro | Resolves to on 32-bit ARM | Resolves to on 64-bit Linux |
|---|---|---|---|
| `uint32_t` | `PRIu32` | `"u"` → `%u` | `"u"` → `%u` |
| `uint64_t` | `PRIu64` | `"llu"` → `%llu` | `"lu"` → `%lu` |
| `size_t` | `%zu` | `%zu` | `%zu` |
| `int16_t` | `PRId16` | `"d"` → `%d` (promoted to `int`) | `"d"` → `%d` (promoted to `int`) |

Key points:

- **`PRIu32` / `PRIu64` / `PRId16`** (from `<inttypes.h>`) expand to the correct length-modified format specifier for each platform. You cannot know whether `uint64_t` is `unsigned long` or `unsigned long long` at compile time without these macros.
- **`%zu`** is the standard C99 conversion for `size_t`, avoiding the `long` vs `unsigned long long` ambiguity that would arise from using `%lu` or `%llu`.
- **`int16_t`** is promoted to `int` by default argument promotion in variadic calls, so `PRId16` (which expands to plain `"d"`) matches correctly on both platforms.