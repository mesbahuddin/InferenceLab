```c
void pa5_output(void)
{
    uint32_t temp = GPIOA->MODER;
    /* Clear bits [11:10] for PA5, then set to 01 (general-purpose output) */
    temp &= ~(3UL << 10);
    temp |=  (1UL << 10);
    GPIOA->MODER = temp;
}
```

**Explanation:**

- Each pin occupies a 2-bit field in `MODER`. Pin PA5 uses bits **[11:10]** (since `pin × 2 = 5 × 2 = 10`).
- We **read-modify-write**: first read the current register into `temp`, then clear only bits 10–11 with `&= ~(3UL << 10)`, and finally set them to `01` (output mode) with `|= (1UL << 10)`.
- Writing back the full value preserves every other pin's configuration.