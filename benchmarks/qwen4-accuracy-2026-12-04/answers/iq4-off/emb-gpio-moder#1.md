```c
void pa5_output(void)
{
    uint32_t val = GPIOA->MODER;
    val &= ~(3UL << (5 * 2));   // clear bits [11:10]
    val |=  (1UL << (5 * 2));   // set bits [11:10] to 01
    GPIOA->MODER = val;
}
```

**How it works:**

1. **Read-modify-write** — we read the entire 32-bit `MODER` register so that every other pin's 2-bit field is preserved.
2. **Clear PA5's field** — each pin owns 2 bits starting at bit `2 × pin_number`. For PA5 that's bits `[11:10]`. We AND with the complement of the mask `3 << 10` (`0x00000C00`) to zero those two bits without touching anything else.
3. **Set to 01** — we OR in `1 << 10` (`0x00000400`), which selects *general-purpose output* mode.
4. **Write back** — a single 32-bit store is atomic on Cortex-M4, so no other pin can be corrupted between the read and the write within this function.