Done. Summary:

- **`answer.c`** — implements `systick_init(void)`:
  - `LOAD = 72000 - 1` (71,999) → 72 MHz / 72,000 counts = 1 ms
  - `VAL = 0` to clear the current-value register
  - `CTRL = CLKSOURCE | TICKINT | ENABLE` → processor-clock source, interrupt enabled, counter running
- **`answer.md`** — brief explanation
- Verified: compiles cleanly with `arm-none-eabi-gcc -mcpu=cortex-m4 -mthumb -std=gnu11 -Wall -Wextra` (no warnings).