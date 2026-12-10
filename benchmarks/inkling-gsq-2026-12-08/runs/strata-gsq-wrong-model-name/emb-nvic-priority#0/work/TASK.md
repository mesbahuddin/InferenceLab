# Task

An STM32F4 project uses FreeRTOS with configPRIO_BITS = 4 and configLIBRARY_MAX_SYSCALL_INTERRUPT_PRIORITY = 5. The USART2 interrupt handler calls xQueueSendFromISR(). Which NVIC preemption priority values (0-15) may USART2 use, and why? Give the exact HAL_NVIC_SetPriority() call you would use.

## What to deliver

Write your answer to `answer.md` (Markdown; put any code in fenced ```c blocks).
