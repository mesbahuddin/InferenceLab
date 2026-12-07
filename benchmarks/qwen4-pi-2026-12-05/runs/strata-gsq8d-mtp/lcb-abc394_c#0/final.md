All done. Summary:

**`solution.py`** — efficient O(n) stack-based approach:

- Process characters left to right, pushing onto a stack.
- A new `WA` can only form when pushing `'A'` onto a `'W'`. When that happens with `k` trailing `W`s on the stack, the repeated leftmost replacement resolves `W^k + A` → `A` + `k` `C`s (e.g., `WWA` → `WAC` → `ACC`), so each trailing `W` becomes a `C`.
- Otherwise just push the character.

**Verification:**
- All 3 samples pass (`WACWA`→`ACCAC`, `WWA`→`ACC`, `WWWWW`→`WWWWW`)
- 20,000 random strings over `{W,A,C}` match a brute-force simulation of the leftmost-replacement rule
- 300,000-char random input (max constraint) produces the correct result in ~0.05s