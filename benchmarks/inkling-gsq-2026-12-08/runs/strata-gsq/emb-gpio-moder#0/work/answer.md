# pa5_output

STM32F4 GPIO MODER register: each pin occupies a 2-bit field (pin 5 -> bits 11:10).
Value 01 = output. To avoid changing other pins, read-modify-write only those two
bits: clear the mask `0x3u << 10`, then set `0x1u << 10`.

The GPIO clock is assumed already enabled (per the task), so no RCC/clock setup is done.
