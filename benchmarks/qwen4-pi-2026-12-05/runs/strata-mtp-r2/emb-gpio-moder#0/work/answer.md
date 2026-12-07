# PA5 output mode

`pa5_output()` performs a read-modify-write on `GPIOA->MODER`:

- Each pin gets 2 bits in MODER; PA5 owns bits [11:10] (shift `2*5`).
- `& ~pin_mask` clears only PA5's two bits, leaving every other pin's mode field untouched.
- `| (1UL << 10)` writes `01` = general-purpose output.

Note the parentheses: `~3UL << 10` would clear bits 0–11 (pins 0–5); the mask must be `~(3UL << 10)`.

Generated code (O2) confirms it only touches PA5:

```
ldr  r3, [r2]      ; read MODER
bic  r3, r3, #3072 ; clear bits 11:10 only
orr  r3, r3, #1024 ; set bit 10 -> 01
str  r3, [r2]      ; write back
```