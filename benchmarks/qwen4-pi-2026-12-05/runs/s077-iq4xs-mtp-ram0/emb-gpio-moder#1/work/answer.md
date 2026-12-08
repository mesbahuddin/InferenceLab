# Solution

`pa5_output()` in `answer.c` uses a read-modify-write on `GPIOA->MODER`:

- PA5's MODER field is the 2-bit group at bits `[2*5+1 : 2*5]` = `[11:10]`.
- `moder &= ~(3UL << 10)` clears only those two bits.
- `moder |= (1UL << 10)` writes `01` (general-purpose output).
- Writing the whole register back preserves every other pin's mode.

The direct `&=` / `|=` avoids the common RMW bug of using a bit set/clear
register (BSRR only affects ODR, not MODER), and a single 32-bit store to the
volatile register is the standard atomic-enough approach for a bare-metal
single-writer context; no FreeRTOS critical section is needed for this simple
register update.

Compiles cleanly with `-Wall -Wextra` for cortex-m4.