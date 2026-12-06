# answer.c explanation

The function prints the four values with format specifiers that exactly match the
argument types on every target:

| Argument  | Type      | Specifier       | Why portable |
|-----------|-----------|-----------------|--------------|
| `count`   | `uint32_t`| `PRIu32`        | Expands to `"u"` on both 32-bit ARM and 64-bit Linux |
| `bytes`   | `uint64_t`| `PRIu64`        | `"llu"` on both — avoids the 32-bit vs 64-bit `unsigned long` mismatch (`%lu` would warn on 32-bit ARM and `%llu` warns on some 64-bit configs) |
| `len`     | `size_t`  | `%zu`           | The standard `size_t` conversion |
| `temp`    | `int16_t` | `PRId16`        | Integer promotions are handled correctly by the macro; avoids `%hd` ambiguity with the promoted `int` |

The `PRI*` macros come from `<inttypes.h>`, which is included via `board.h`.

Verified to compile warning-free with `-Wall -Wextra` on arm-none-eabi-gcc 14.3.1
(`-mcpu=cortex-m4 -mthumb -std=gnu11`).