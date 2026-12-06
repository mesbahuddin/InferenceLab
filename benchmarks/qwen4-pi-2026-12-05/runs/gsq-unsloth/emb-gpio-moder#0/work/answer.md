# Explanation

Each pin owns 2 bits of GPIOA->MODER: pin *n* occupies bits [2n+1 : 2n].
PA5 therefore uses bits [11:10], and mode `01` = general-purpose output.

The code does an atomic-in-register read-modify-write (single 32-bit store):

```c
GPIOA->MODER = (GPIOA->MODER & ~(3UL << 10)) | (1UL << 10);
```

- `~(3UL << 10)` clears only bits 11:10, leaving all other pins untouched.
- `1UL << 10` sets the field to `01` (output mode).

The GPIOA clock is already enabled per the task, and the single volatile store
means this is safe as a plain register update (no RMW race on other fields).