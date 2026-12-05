# Task

On an STM32F1 running at a 72 MHz core clock, write `void systick_init(void)` that makes SysTick interrupt every 1 ms using the processor clock. Use only these CMSIS definitions (they are already included):

```c
#include <stdint.h>
typedef struct { volatile uint32_t CTRL, LOAD, VAL; volatile const uint32_t CALIB; } SysTick_Type;
#define SysTick ((SysTick_Type *)0xE000E010UL)
#define SysTick_CTRL_CLKSOURCE_Msk (1UL << 2)
#define SysTick_CTRL_TICKINT_Msk   (1UL << 1)
#define SysTick_CTRL_ENABLE_Msk    (1UL << 0)
```

Do not call SysTick_Config().

## What to deliver

Write the complete C code to `answer.c` (you may add an explanation in `answer.md`). The declarations the task says are already included are in `include/board.h` (stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include "board.h"`. You can check that it compiles for the target with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
