Done. The solution is in `solution.py`:

**Approach:** Process the string left to right with a stack. Only `'A'` can create a new `WA` pair (with a `W` on top of the stack). When an `A` is pushed and there are `k` consecutive `W`s on top of the stack, the cascade effect (repeated leftmost `WA`→`AC` replacements) is equivalent to the `A` moving left through all those `W`s, depositing a `C` behind each — so we pop the `k` `W`s and push `A` followed by `k` `C`s. Everything else is pushed as-is. This runs in O(n).

**Verification:**
- All 3 samples pass (`WACWA`→`ACCAC`, `WWA`→`ACC`, `WWWWW`→`WWWWW`)
- Fuzz-tested against a brute-force leftmost-replacement simulator on 50,000 random strings — all matched
- Handles 3×10⁵ input in ~0.05s