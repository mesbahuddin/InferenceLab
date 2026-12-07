# Explanation

On STM32F4, each GPIO pin's mode is controlled by a 2-bit field in `MODER`; pin *n*
occupies bits `[2n+1:2n]`. For PA5 that is bits `[11:10]`. The value `01` selects
general-purpose output mode.

`pa5_output()` performs a read-modify-write on `GPIOA->MODER`:

```c
GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
```

- `GPIOA->MODER` — read the current 32-bit register (all 16 pins' mode fields).
- `& ~(0x3UL << 10)` — mask: clears exactly the two PA5 mode bits (`11` at positions
  11:10) and leaves every other bit unchanged.
- `| (0x1UL << 10)` — sets the PA5 field to `01` (output mode).

Because only the PA5 bits are modified, this is correct regardless of PA5's previous
value — whether it was analog (`11`), alternate function (`10`), input (`00`), or
already output (`01`). Only `MODER` is touched, and the GPIOA clock is assumed to be
already enabled, so no other registers or clock setup are needed.