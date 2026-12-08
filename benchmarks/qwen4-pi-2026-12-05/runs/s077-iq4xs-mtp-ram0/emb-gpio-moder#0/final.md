Done. Compiles cleanly for cortex-m4 with `-Wall -Wextra`.

**`answer.c`:**
```c
#include "board.h"

void pa5_output(void)
{
    GPIOA->MODER = (GPIOA->MODER & ~0xC00UL) | 0x400UL;
}
```

Reasoning: MODER uses 2 bits per pin, so PA5 occupies bits [11:10]. The code clears just that field (`~0xC00UL`) and writes `01` (`0x400UL` = bit 10 set, bit 11 clear), a read-modify-write that leaves all other pins' mode bits unchanged. `answer.md` documents this.