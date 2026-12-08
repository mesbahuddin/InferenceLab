# PA5 general-purpose output

The STM32 GPIO MODER register has 2 bits per pin (`00` input, `01` general-purpose
output, `10` alternate, `11` analog). PA5 is controlled by bits 11:10
(`2*5 = 10` and `2*5+1 = 11`).

Since MODER is a single 32-bit register shared by all 16 pins of port A, we must
use a read-modify-write to change only the PA5 field:

1. Read MODER.
2. Clear bits 11:10 (`&= ~(3 << 10)`).
3. Set the field to `01` (`|= (1 << 10)`).
4. Write it back.

This leaves every other pin's mode untouched. The members are declared `volatile`,
so the compiler performs the register accesses exactly as written (no reordering or
caching), which matters for memory-mapped hardware registers.

Compiles cleanly for Cortex-M4 with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb
-std=gnu11 -Wall -Wextra`.