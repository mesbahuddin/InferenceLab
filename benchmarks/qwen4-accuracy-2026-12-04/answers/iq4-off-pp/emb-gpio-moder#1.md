```c
void pa5_output(void)
{
    uint32_t val = GPIOA->MODER;
    val &= ~(3U << (PA5 * 2));   // clear both bits for PA5
    val |=  (1U << (PA5 * 2));   // set MODER to 01 (general-purpose output)
    GPIOA->MODER = val;
}
```

**How it works:**

- Each pin in `MODER` occupies a 2-bit field. Pin PA5 maps to bits `[11:10]` (i.e., `5 × 2 = 10`).
- **Read-modify-write** is used so only PA5's two bits are touched:
  1. Read the current `MODER` value.
  2. Clear bits `[11:10]` with a masked AND (`~(3 << 10)`).
  3. Set them to `01` (general-purpose output) with an OR (`1 << 10`).
  4. Write the result back.

No other pin's mode bits are affected because only PA5's two-bit field is masked and modified.