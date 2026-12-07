# answer.c

`pa5_output()` configures pin PA5 as a general-purpose output using a
read-modify-write on `GPIOA->MODER`:

- PA5 corresponds to the 2-bit field `MODER[11:10]` (pin *n* uses bits `[2n+1 : 2n]`).
- `mask = 3 << 10` isolates only those two bits, so `MODER & ~mask` clears
  PA5's field while every other pin's mode bits are preserved.
- The value `1 << 10` writes `01` (general-purpose output) into PA5's field.

Only `GPIOA->MODER` is written; no other registers are touched, and the
GPIOA clock is assumed already enabled.

Compiles cleanly with `arm-none-eabi-gcc -Wall -Wextra` (no warnings).