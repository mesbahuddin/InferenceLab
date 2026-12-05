Done. Delivered:

- **`answer.c`** — `log_stats` prints all four values with the portable `PRIu32`/`PRIu64`/`%zu`/`PRId16` macros from `<inttypes.h>`, which is exactly why the task's header includes it: `uint32_t` is `unsigned int` on 32-bit ARM but plain `uint64_t`/`%llu` vs `%I64` differs between newlib and 64-bit Linux, and the macros hide that.
- **`answer.md`** — brief explanation.

Verified compilation with the given command:

```
arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
```

Compiles cleanly with no warnings (no host gcc/cl available in this environment to double-check the Linux side, but the code only uses standard C99/`__STDC_FORMAT_MACROS`-free `inttypes.h` macros, so it's portable by construction).