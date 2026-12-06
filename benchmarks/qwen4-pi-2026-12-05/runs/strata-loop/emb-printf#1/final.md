Done. 

**Deliverables:**
- `answer.c` — starts with `#include "board.h"` and implements `log_stats` using `PRIu32`, `PRIu64`, `PRId16` (from `<inttypes.h>`, already provided by board.h) and `%zu` for `size_t`. These macros adapt to each platform's actual type widths, so the output is correct on both 32-bit ARM/newlib and 64-bit Linux.
- `answer.md` — brief explanation.

**Verification:** compiled with the target toolchain
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Wformat=2 -Iinclude` — clean, no warnings. No host gcc/cc was available in this environment for a Linux-side compile, but the stdint format macros guarantee portability by construction.