# systick_init

SysTick counts down from `LOAD` to 0, then wraps and reloads — one full count = one interrupt when TICKINT is set.

- 72 MHz clock → 1 ms = 72,000 ticks
- `LOAD = 72000 - 1 = 71999` (the counter reloads from LOAD, so subtract 1)
- `CTRL`: CLKSOURCE (processor clock) | TICKINT (interrupt each wrap) | ENABLE
- SysTick is disabled while LOAD/VAL are configured, then enabled.

Compiles cleanly with the given toolchain flags (`-Wall -Wextra`, no warnings).
