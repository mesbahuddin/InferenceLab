Done. Delivered in `F:/InferenceLab/benchmarks/inkling-engines-2026-12-05/runs/unsloth/emb-gpio-moder#1/work`:

- `answer.c` — `void pa5_output(void)` sets GPIOA→MODER bits [11:10] to `01` (PA5 output) via read-modify-write, leaving all other pins untouched:
  ```c
  GPIOA->MODER = (GPIOA->MODER & ~(0x3u << 10)) | (0x1u << 10);
  ```
- `answer.md` — brief explanation.

Verified it compiles cleanly with the given arm-none-eabi-gcc command (`-Wall -Wextra`, no warnings).