Done. Summary:

- **`answer.c`** — implements `log_stats` with one `printf` line using `PRIu32`, `PRIu64`, `%zu`, and `PRId16` (with an `(int)` cast on `temp` to match default argument promotion).
- **`answer.md`** — brief explanation.
- Verified warning-free (`-Wall -Wextra`) with both `arm-none-eabi-gcc` (Cortex-M4) and 64-bit Linux `gcc`.