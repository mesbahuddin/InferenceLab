Done. The solution is in `solution.py`:

**Approach:** Use a stack-based simulation. Process the string left to right; when an `'A'` is encountered and the stack top is `'W'`, pop the `W` (repeatedly, to handle chains like `WWA`) and emit `'A'` followed by one `'C'` per popped `W`. Any other character is just pushed. This is O(n) since each character is pushed/popped at most once — easily handling the 3×10⁵ limit (~0.09s on a 300k worst-case input).

**Verification:**
- All 3 samples match (`WACWA`→`ACCAC`, `WWA`→`ACC`, `WWWWW`→`WWWWW`)
- 3000 randomized tests against a brute-force simulator (always replace leftmost `WA` until none remain) all pass