Done. Delivered:

- **`answer.c`** — `log_stats` prints all four values on one line:
  ```c
  void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)
  {
      printf("count=%" PRIu32 " bytes=%" PRIu64 " len=%zu temp=%" PRId16 "\n",
             count, bytes, len, temp);
  }
  ```
- **`answer.md`** — explanation of the portability choices.

Key point: using `PRIu64` (rather than `%lu`/`%llu`) is what makes it warning-free on both targets, since it expands to `"llu"` on 32-bit newlib and `"lu"` on 64-bit glibc; `%zu` handles `size_t` and `PRId16` handles the signed 16-bit value.

Verified: compiles cleanly with the provided `arm-none-eabi-gcc` command (`-Wall -Wextra`, cortex-m4). No host compiler was available in this environment to double-check 64-bit Linux, but the code uses only standard C99 format macros, which are correct there.