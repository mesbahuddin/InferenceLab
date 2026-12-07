# Task

Write `void log_stats(uint32_t count, uint64_t bytes, size_t len, int16_t temp)` that prints all four values on one line with printf. It must be correct and warning-free on both 32-bit ARM (newlib) and 64-bit Linux.

## What to deliver

Write the complete C code to `answer.c` (you may add an explanation in `answer.md`). The declarations the task says are already included are in `include/board.h` (stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include "board.h"`. You can check that it compiles for the target with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
