# PA5 output mode

PA5's mode is controlled by bits [11:10] of `GPIOA->MODER` (2 bits per pin,
pin *n* at bits `[2n+1:2n]`). Writing the value `01` selects general-purpose
output.

The read-modify-write `GPIOA->MODER |= (1UL << (5 * 2))` sets only those two
bits; all other pins' MODER fields keep their previous values. The register is
`volatile`, so the compiler emits a proper load/modify/store.

If this function could run concurrently with other code touching MODER
(e.g., an ISR), wrap it in a critical section (disable interrupts around the
access or use an atomic bit-band/RMW protection); in the single-context case
given here, the plain RMW is sufficient.

Verified: compiles cleanly with
`arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra -Iinclude`.