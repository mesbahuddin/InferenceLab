```c
#include <stdint.h>
#include <stddef.h>
#include <inttypes.h>
#include <stdio.h>

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
           count, bytes, len, temp);
}
```

**Why this is portable:**

| Argument | Format macro | Reason |
|----------|-------------|--------|
| `uint32_t count` | `PRIu32` | Expands to `u` on both platforms (both have 32-bit `unsigned int`) |
| `uint64_t bytes` | `PRIu64` | Expands to `llu` on 32-bit ARM (where `unsigned long` is 32-bit) and `lu` on 64-bit Linux |
| `size_t len` | `%zu` | Standard C99 length modifier for `size_t`; both platforms support it |
| `int16_t temp` | `PRId16` | Expands to `hd` or `d` depending on whether the default promotion to `int` matches |

Using the `PRI*` macros from `<inttypes.h>` (rather than hand-picked `%lu`, `%llu`, etc.) ensures the correct length modifier is selected by the compiler for each target, eliminating format warnings. The `int16_t` argument undergoes default integer promotion to `int`, which `PRId16` accounts for correctly on both ABIs.