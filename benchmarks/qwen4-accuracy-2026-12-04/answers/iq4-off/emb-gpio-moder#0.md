```c
void pa5_output(void)
{
    uint32_t temp = GPIOA->MODER;
    temp &= ~(0x3UL << (5 * 2));       // clear bits [11:10]
    temp |=  (0x1UL << (5 * 2));       // set PA5 MODER = 01 (general-purpose output)
    GPIOA->MODER = temp;
}
```

**How it works:**

1. **Read-modify-write** — we read the entire `MODER` register, change only the bits we care about, and write it back, so every other pin's configuration is preserved.
2. **Bit position** — each pin owns 2 bits in `MODER`. PA5 uses bits **[11:10]** (i.e., `2 × 5 = 10`).
3. **Clear then set** — `~(0x3 << 10)` zeroes bits 11 and 10; then `0x1 << 10` writes `01` (output mode).