Done. `answer.c`:

```c
#include "board.h"

void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
}
```

- Pin 5 → MODER bits 10–11; `01` = output. Other pins' fields are preserved via read-modify-write.
- Compiled cleanly with the given toolchain (`-Wall -Wextra`, no warnings).
- Brief explanation also written to `answer.md`.