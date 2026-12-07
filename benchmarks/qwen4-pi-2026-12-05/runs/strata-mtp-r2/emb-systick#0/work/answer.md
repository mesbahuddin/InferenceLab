# Explanation

- **Clock source:** `SysTick_CTRL_CLKSOURCE_Msk` selects the processor clock (Fclk), which on this STM32F1 is the 72 MHz core clock.
- **Reload value:** SysTick decrements from `LOAD` down to 0 and interrupts when it wraps. Each tick is one clock period, so a 1 ms period needs 72,000,000 / 1,000 = 72,000 ticks. Since the counter goes through LOAD+1 states (LOAD, LOAD-1, ..., 0), the correct setting is `LOAD = 72000 - 1 = 71999`.
- **CTRL bits:** `TICKINT` enables the exception so the CPU is interrupted each period, and `ENABLE` starts the counter. `VAL = 0` is a conventional clear for a clean first period (optional but tidy).
- Per the task, `SysTick_Config()` is not used; the registers are programmed directly.

Compiles cleanly for the target with:

    arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude -c answer.c -o answer.o