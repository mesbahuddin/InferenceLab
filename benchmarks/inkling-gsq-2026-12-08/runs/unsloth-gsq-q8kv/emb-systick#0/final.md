Done. `answer.c` compiles cleanly with `-Wall -Wextra`.

Key points:
- 72 MHz → 1 ms = 72,000 processor clocks; SysTick counts down from `LOAD`, so `LOAD = 71999` (24-bit field, `0x1187F`).
- `VAL = 0` resets the counter, then `CTRL` sets `CLKSOURCE` (processor clock) + `TICKINT` (interrupt on tick) + `ENABLE`.
- `answer.md` has a short explanation.