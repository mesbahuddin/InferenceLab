# PA5 output mode

`GPIOA->MODER` assigns 2 bits per pin (`4*pin+1 : 4*pin`), so PA5 occupies bits [11:10].
Value `01` = general-purpose output.

The function performs a read-modify-write on the whole register: it clears only the PA5
field (mask `~(3 << 10)`), then sets `01` in it. Every other pin's 2-bit field is written
back with its existing value, so no other pin's mode changes. MODER has no write-one-to-clear
mechanism, so RMW is the correct approach (unlike setting the output level, which could use
BSRR atomically).