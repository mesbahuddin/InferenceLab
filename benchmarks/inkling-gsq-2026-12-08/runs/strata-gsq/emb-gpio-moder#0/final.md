Done. `answer.c` sets PA5's MODER field (bits 11:10) to `01` via read-modify-write of only those two bits, leaving other pins untouched. It compiles cleanly with the specified command (`-Wall -Wextra`, no warnings).

- `answer.c` — implementation
- `answer.md` — brief explanation