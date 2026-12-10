# pa5_output

MODER holds a 2-bit field per pin. Pin 5 occupies bits 10–11 (5 * 2 = 10).
Value 01 selects output mode, so the function clears bits 10–11 and sets them to `01`:

```c
GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 10)) | (0x1UL << 10);
```

Only bits 10–11 are modified; every other pin's mode is left untouched.
