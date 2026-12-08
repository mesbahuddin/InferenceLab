Done. The task is solved.

**Summary of the approach** (`solution.py`):

The key insight: replacing the leftmost `WA` with `AC` is equivalent to each `A` "eating" the contiguous run of `W`s immediately to its left — a run of *k* W's followed by `A` becomes `A` followed by *k* C's (verified: `WWA` → `ACC`, and the chain reaction in the leftmost-first order).

So the program processes the string left to right with a stack:
- `W` or other letters: push as-is
- `A`: pop all trailing `W`s (count *k*), then push `A` followed by *k* C's

**Verification:**
- All 3 samples pass (`WACWA`→`ACCAC`, `WWA`→`ACC`, `WWWWW`→`WWWWW`)
- 2000 random fuzz tests against a naive brute-force implementation all match
- Performance: max input (3×10⁵ chars) runs in ~0.05s, O(n) time