Done. `answer.c` contains:

```c
#include "board.h"

void pa5_output(void)
{
    uint32_t moder = GPIOA->MODER;
    moder &= ~(0x3u << (5 * 2));   /* clear PA5 MODER field */
    moder |=  (0x1u << (5 * 2));   /* 01 = general-purpose output */
    GPIOA->MODER = moder;
}
```

- Read-modify-write of `MODER` preserves all other pins' modes (PA5 uses bits [11:10]).
- Compiles cleanly with the specified arm-none-eabi-gcc invocation (`-Wall -Wextra`, no warnings); `answer.o` removed afterward to keep the folder tidy.
- Brief explanation also in `answer.md`.