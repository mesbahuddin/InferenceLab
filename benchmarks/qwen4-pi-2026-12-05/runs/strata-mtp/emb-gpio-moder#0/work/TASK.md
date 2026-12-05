# Task

On an STM32F4, write `void pa5_output(void)` that puts PA5 into general-purpose output mode (MODER field value 01) without changing any other pin's mode. The GPIOA clock is already on and these definitions are included:

```c
#include <stdint.h>
typedef struct { volatile uint32_t MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR, LCKR, AFR[2]; } GPIO_TypeDef;
#define GPIOA ((GPIO_TypeDef *)0x40020000UL)
```

## What to deliver

Write the complete C code to `answer.c` (you may add an explanation in `answer.md`). The declarations the task says are already included are in `include/board.h` (stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include "board.h"`. You can check that it compiles for the target with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
