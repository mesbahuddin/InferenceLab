Done. `answer.c` compiles cleanly with the specified flags (`-Wall -Wextra`, no warnings).

- `answer.c`: implements `systick_init()` — disables SysTick, loads `72000 - 1 = 71999`, clears VAL, then enables SysTick with processor clock source, tick interrupt, and enable bit (no `SysTick_Config()`).
- `answer.md`: brief explanation of the math and bit settings.