# answer.c

The function prints all four values using the portable `inttypes.h` macros:

- `PRIu32` for `uint32_t count`
- `PRIu64` for `uint64_t bytes` (avoids assuming `%lu` vs `%llu`)
- `%zu` for `size_t len` (C99-standard, correct on both ABIs)
- `PRId16` for `int16_t temp`

Because the width/specifier comes from the macros rather than hardcoded `%lu`/`%llu`,
the code is format-safe on 32-bit ARM (newlib, where `uint64_t` is `long long`) and
on 64-bit Linux (where `uint64_t` is `long`), and compiles warning-free with
`-Wall -Wextra` on both.

Verified with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" \
      -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude \
      -c answer.c -o answer.o   # compiles cleanly, no warnings