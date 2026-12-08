# Explanation

`printf`'s integer conversion specifiers are tied to exact C types, and the
types behind `uint32_t`, `uint64_t` and `size_t` are *not* the same on the two
targets:

| target | uint32_t | uint64_t | size_t |
|---|---|---|---|
| 32-bit ARM (newlib) | `unsigned long` | `unsigned long long` | `unsigned int` |
| 64-bit Linux (glibc) | `unsigned int` | `unsigned long` | `unsigned long` |

So `%u`, `%lu`, `%llu` and `%zu` each break on at least one of them (or at best
`%zu` is the only portable one for `size_t`, while there is no portable specifier
for `uint32_t`/`uint64_t` at all without the macros).

The portable solution is `<inttypes.h>` (already pulled in by `board.h`):
widen every argument to `uintmax_t` / `intmax_t` — types that exist on both
targets and have well-defined format macros `PRIuMAX` / `PRIdMAX` — and let the
compiler do the sign/width conversion at the call site. That also means the
`int16_t` sign-extends correctly through the `intmax_t` cast, so negative
temperatures print correctly.

Verified warning-free with `-Wall -Wextra -Wformat=2` using
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11` and host gcc; the
runtime output is `count=7 bytes=1234567890123 len=42 temp=-1234`.
