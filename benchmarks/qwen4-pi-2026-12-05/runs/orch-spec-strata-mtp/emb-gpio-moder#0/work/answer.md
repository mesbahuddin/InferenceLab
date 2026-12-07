# PA5 as general-purpose output (STM32F4 MODER)

On the STM32F4, each GPIO pin has a 2-bit mode field in `MODER`. Pin PA5 uses
bits [11:10] (pin *n* occupies bits `[2n+1 : 2n]`). The value `01` means
general-purpose output; `00` is input, `10` alternate function, `11` analog.

`pa5_output()` performs a **read-modify-write**:

1. Read the current `MODER` register.
2. `moder &= ~(3UL << 10)` clears only PA5's 2-bit field, leaving every other
   pin's mode bits untouched. Using an explicit mask (rather than a direct
   assignment) is what makes this robust: whatever PA5's previous mode was
   (input, analog, or alternate), it is first zeroed, then set to `01`, so the
   result is always `01` — no read/modify pitfalls from the prior value.
3. `moder |= (1UL << 10)` sets the field to `01`.
4. Write the value back to `MODER` in a single store.

`MODER` is declared `volatile` in `board.h`, so the compiler must actually
perform the load and store (no caching or reordering that would break the
read-modify-write). The GPIOA clock is assumed already enabled, and per the
task no `main()` or extra code is included.