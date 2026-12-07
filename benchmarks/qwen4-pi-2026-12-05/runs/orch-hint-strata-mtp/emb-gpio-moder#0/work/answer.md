# PA5 output mode

`answer.c` includes `board.h` and implements `pa5_output()`.

- PA5 is controlled by the 2-bit field `MODER[11:10]` (pin *n* uses bits `[2n+1:2n]`, here `5*2 = 10`).
- First step clears both bits with a read-modify-write (`&= ~(3UL << 10)`), so the result does not depend on their prior value.
- Second step ORs in `01`, the general-purpose output encoding.
- All other pins' mode bits are untouched, since only bits 11:10 are masked.
- GPIOA's clock is already enabled, so no clock configuration is needed.