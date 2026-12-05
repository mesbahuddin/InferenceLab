# PA5 output-mode setup

`answer.c` implements `pa5_output(void)`:

- On the STM32F4, `GPIOA->MODER` configures 2 bits per pin. PA5 is pin 5, so its
  field is bits **[11:10]** (`2*5 = 10`).
- Field value **01** = general-purpose output.
- To change only PA5 without touching other pins, we do a read-modify-write:
  1. Read `MODER`.
  2. Clear bits [11:10] with the mask `3 << 10`.
  3. OR in the value `1 << 10` (01).
  4. Write it back.

All other bits are copied unchanged from the read, so no other pin's mode is
modified. `MODER` is accessed as a single aligned 32-bit volatile access.

Note: `board.h` here only provides the GPIO register definitions (no CMSIS core
intrinsics), so the code uses a plain RMW rather than a PRIMASK critical section.
In a full CMSIS/FreeRTOS project you would wrap the RMW with `__disable_irq()` /
BASEPRI masking to also make it atomic against higher-priority interrupt handlers
that touch `MODER`.