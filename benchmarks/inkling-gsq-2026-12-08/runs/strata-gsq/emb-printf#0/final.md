Done. `answer.c` is written and verified:

- Compiles warning-free with the ARM toolchain (`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra`) and with the host gcc — both without warnings.
- Uses `inttypes.h` macros (`PRIu32`, `PRIu64`, `PRIdPTR`) with explicit casts so `-Wformat` is satisfied regardless of platform width (`size_t` is 32-bit on ARM, 64-bit on Linux).
- Runtime smoke test on the host prints e.g. `count=42 bytes=18446744073709551615 len=123456789 temp=-7`.

Explanation is in `answer.md`.