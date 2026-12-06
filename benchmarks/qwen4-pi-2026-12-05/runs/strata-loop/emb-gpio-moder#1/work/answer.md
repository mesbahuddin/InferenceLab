# Explanation

On STM32F4, each GPIO pin's mode is a 2-bit field in `MODER`, with pin *n*
occupying bits `[2n+1 : 2n]`. For PA5, that is bits `[11:10]`, where `01`
selects general-purpose output.

The function does a read-modify-write:

1. Read `MODER`.
2. Clear only bits `[11:10]` (`& ~field_mask`).
3. Set them to `01` (`| (1UL << 10)`).

This changes only PA5's mode; every other pin's 2-bit field is untouched.
The RMW sequence is safe from interrupt-context races here since the task
states no ISR touches MODER concurrently; if that assumption changed, the
update would need a critical section or an atomic bit-band/BM-style write.