Done. Deliverables in `F:/InferenceLab/benchmarks/inkling-engines-2026-12-05/runs/unsloth/emb-printf#1/work/`:

- `answer.c` — the implementation
- `answer.md` — explanation
- `answer.o` — build artifact from the required target check (left as the task's compile command produces it)

Key points:
- Format specifiers use `<inttypes.h>` macros (`PRIu32`, `PRIu64`, `%zu`, `PRId16`) so they match the actual integer/size types on both 32-bit ARM (newlib) and 64-bit Linux.
- Compiled warning-free with the exact STM32CubeCLT `arm-none-eabi-gcc` command from the task, and warning-free on 64-bit Linux (gcc 15.2.0 via WSL).
- Runtime-tested on 64-bit Linux: prints `count=4294967295 bytes=18446744073709551615 len=16 temp=-32768` and `count=0 bytes=0 len=0 temp=32767` — all correct.