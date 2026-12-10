# log_stats — portable printf

```c
printf("count=%" PRIu32 " bytes=%s len=%lu temp=%d\n",
       count, u64_to_dec(bytes, buf), (unsigned long)len, (int)temp);
```

| Value | Type on ARM (newlib) | Type on x86-64 Linux | Specifier used |
|---|---|---|---|
| `count` | `uint32_t` = `unsigned long` | `unsigned int` | `PRIu32` (a plain `%u` or `%lu` warns on one of the two targets) |
| `bytes` | `uint64_t` = `unsigned long long` | `unsigned long` | turned into a decimal string by hand, then `%s` |
| `len` | `size_t` = `unsigned int` | `unsigned long` | cast to `unsigned long`, then `%lu` |
| `temp` | `int16_t` → promoted to `int` | same | `%d` (the same as `PRId16`) |

## Why not just use `PRIu64` and `%zu`?

On a hosted glibc system, `"%" PRIu64` and `%zu` are both correct. But STM32 projects usually link
**newlib-nano** (`--specs=nano.specs`), and its `printf` is built without `long long` support.
With nano, `%llu` (what `PRIu64` expands to on ARM) gives wrong output, and later arguments
get misread too. The compiler can't catch this because the problem is in the library, not the
format string.

So:
- `bytes` goes through a small helper that divides by 10 repeatedly. It works with any libc.
- `len` is cast to `unsigned long`, which is at least as wide as `size_t` on both targets
  (32-bit on ARM, 64-bit on LP64 Linux), so nothing is lost. `%lu` works on nano.

If you know you always link full newlib or glibc, this simpler version is also correct and warning-free:

```c
printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%d\n", count, bytes, len, temp);
```

## Checking

- `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Wformat=2 -Wconversion`: no warnings.
- Host gcc with the same warning flags: no warnings. Output for the edge cases
  `UINT32_MAX, UINT64_MAX, 12345, -40` → `count=4294967295 bytes=18446744073709551615 len=12345 temp=-40`.
