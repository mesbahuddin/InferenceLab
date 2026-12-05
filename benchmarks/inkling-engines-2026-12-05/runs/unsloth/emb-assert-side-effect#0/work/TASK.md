# Task

Review this FreeRTOS task code. In release builds configASSERT() is defined as empty. What goes wrong, and how should it be written? Give the corrected function.

```c
void producer_step(uint32_t value)
{
    configASSERT(xQueueSend(rx_queue, &value, 0) == pdPASS);
}
```

The FreeRTOS declarations are already included.

## What to deliver

Write the complete C code to `answer.c` (you may add an explanation in `answer.md`). The declarations the task says are already included are in `include/board.h` (stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include "board.h"`. You can check that it compiles for the target with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
