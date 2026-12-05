# PA5 output mode

Each GPIO pin owns 2 bits of `MODER`; pin PA5 uses bits [11:10] (2 × 5).
The function does a read-modify-write: it clears bits [11:10] with a
mask of `3 << 10`, then sets them to `01` (general-purpose output).
Since only those two bits are touched, every other pin's mode is
left unchanged. The pointer to `MODER` is `volatile` so the compiler
cannot optimize away the read or the write.