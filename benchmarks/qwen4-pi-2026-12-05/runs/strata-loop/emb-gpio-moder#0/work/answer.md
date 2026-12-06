# Explanation

On STM32F4, each GPIO pin owns 2 bits in its port's `MODER` register
(`00` = input, `01` = general-purpose output, `10` = alternate, `11` = analog).
PA5 therefore maps to MODER bits [11:10], i.e. shift `2 * 5 = 10`.

`pa5_output()` performs a read-modify-write on `GPIOA->MODER`:

1. `GPIOA->MODER & ~(3u << 10)` — clears only the PA5 field (bits 11:10),
   leaving every other pin's mode untouched.
2. `| (1u << 10)` — writes `01` into that field, selecting general-purpose
   output.

Since only PA5's two bits are modified, no other pin's mode changes. (An
alternative safe approach on STM32 is to write `1u << shift` only into the
target bits via a masked store; a plain single-bit write would not work here
because `01` is written by writing 1 into the low bit of the pair.)