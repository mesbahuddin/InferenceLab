<thinking>
The key issue: printf format specifiers. Use <inttypes.h> with PRIu32, PRIu64, PRIuPTR or PRIuMAX for size_t, and PRId16 for int16_t (promoted to int, but %d works... actually int16_t promotes to int so "%d" is fine, but PRId16 is also fine and portable). size_t needs %zu (C99, both support) or PRIuPTR/ casts. Safest: cast size_t to uintmax_t and use PRIuMAX. Also int16_t promotes to int so %d is correct and warning-free.

Use PRIu64 for uint64_t. Note on 32-bit ARM newlib, uint64_t is unsigned long long, PRIu64 handles it. On 64-bit Linux uint64_t is unsigned long.

Also newlib's printf supports PRIu64 only if... it's fine with standard headers. Some old embedded need -D__STDC_FORMAT_MACROS in C++ but in C it's fine.

Write code:

```c
#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%" PRIuMAX " temp=%" PRId16 "\n",
           count, bytes, (uintmax_t)len, temp);
}
```

Note: PRId16 with int16_t promoted to int — the format expects intmax_t? No: PRId16 expands to "d" (or "hd" on some platforms), and passing int16_t promotes to int; with "hd" that's fine, with "d" fine. Some platforms define PRId16 as "hd" — with default argument promotion the value is int, and %hd with an int argument is technically... In C, printf's h modifier with promoted int argument is fine (variadic promotion applies; the h conversion applies to the promoted type which is int). So it's correct. Good.

Explain briefly. Also mention PRIuMAX requires uintmax_t from stdint.h.

Keep concise.
</thinking>

## Code

```c
#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>

void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
{
    printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%" PRIuMAX
           " temp=%" PRId16 "\n",
           count, bytes, (uintmax_t)len, temp);
}
```

## Why this is portable

The trap is that the *width* of the integer types is not what varies across these platforms — the *underlying type* is, and `-Wformat` checks the actual promoted type:

| Type | 32-bit ARM (newlib) | 64-bit Linux (LP64) | Portable fix |
|---|---|---|---|
| `uint32_t` | `unsigned long` | `unsigned int` | `PRIu32` |
| `uint64_t` | `unsigned long long` | `unsigned long` | `PRIu64` |
| `size_t` | `unsigned int` | `unsigned long` | cast to `uintmax_t` + `PRIuMAX` |
| `int16_t` | `int` (promoted) | `int` (promoted) | `PRId16` |

Key points:

- **`PRIu32`/`PRIu64`** expand to the correct literal (`"lu"` vs `"llu"` on ARM; `"u"` vs `"lu"` on Linux), so the same source works on both. Writing `"%llu"` would break `-Wformat` on Linux/`uint64_t = unsigned long`; `"%lu"` breaks on ARM.
- **`size_t`**: `%zu` would also work on both of these targets, but `PRIuMAX` with an explicit `(uintmax_t)` cast is the bulletproof choice (e.g. it still works if someone later builds for a target where `%zu` is unavailable, and it makes the intent explicit). Note the cast is *required* — passing a `size_t` where `uintmax_t` is expected would be a format/type mismatch.
- **`int16_t`**: default argument promotion means it arrives in `printf` as an `int`, so a bare `%d` would also be correct and warning-free. `PRId16` is used for clarity and self-documentation; on platforms where it expands to `"hd"`, `h` with a promoted `int` argument is still perfectly valid C.
- **`inttypes.h`** must be included *before* use; in C the `__STDC_FORMAT_MACROS` define is not needed (that's a C++ pre-C++11 quirk).

One portability caveat beyond `printf`: if you later want to *scan* these values with `scanf`, the same macros exist (`SCNu32`, etc.), but some minimal-libc `sscanf` implementations don't honour the `l`/`ll` length modifiers — worth testing if that path matters.