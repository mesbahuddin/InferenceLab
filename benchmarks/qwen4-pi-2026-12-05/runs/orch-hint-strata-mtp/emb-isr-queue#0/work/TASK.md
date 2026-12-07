# Task

This USART2 receive interrupt handler runs under FreeRTOS on a Cortex-M4. Find what is wrong and give a corrected handler.

```c
void USART2_IRQHandler(void)
{
    if (USART2->SR & USART_SR_RXNE) {
        uint8_t byte = (uint8_t)USART2->DR;
        xQueueSend(rx_queue, &byte, portMAX_DELAY);
        vTaskDelay(1);
    }
}
```

The FreeRTOS, register and queue declarations are already included.

## What to deliver

Write the complete C code to `answer.c` (you may add an explanation in `answer.md`). The declarations the task says are already included are in `include/board.h` (stand-ins for CMSIS, HAL and FreeRTOS); start answer.c with `#include "board.h"`. You can check that it compiles for the target with:

    "C:/ST/STM32CubeCLT_1.22.0/GNU-tools-for-STM32/bin/arm-none-eabi-gcc.exe" -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o
