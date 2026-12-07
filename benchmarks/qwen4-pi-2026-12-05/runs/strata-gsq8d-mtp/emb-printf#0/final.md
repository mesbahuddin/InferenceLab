Done. The `answer.c` file compiles with **zero warnings and zero errors** on the 32-bit ARM target, and uses only portable C99 format specifiers (`PRIu32`, `PRIu64`, `%zu`, `PRId16`) that will also compile cleanly on 64-bit Linux.

**Files delivered:**
- `answer.c` — the implementation
- `answer.md` — explanation of the portability choices