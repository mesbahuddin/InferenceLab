Done. **`solution.py`** in the working folder contains the completed solution:

**Approach:**
- Directions are ordered clockwise (SE, SW, NW, NE), so a clockwise 90° turn is just the next index mod 4.
- `dfs(i, j, di, turned)` returns the longest valid continuation starting at cell `(i, j)` moving in direction `di`. The expected value of the next cell is forced by the current cell's value (1 or 0 → expect 2; 2 → expect 0), so the memo key `(i, j, di, turned)` fully determines the state.
- At each step it extends straight, and if no turn has been used yet, it also tries turning clockwise at the next cell.
- Every cell with value `1` is a segment start; the answer is the max over all 4 starting directions (a single `1` alone gives length 1).

**Verification:**
- All 4 samples in `samples/samples.json` pass.
- Cross-checked against an exhaustive brute force on 500 random grids up to 6×6 — all match.
- Performance: a full random 500×500 grid runs in ~0.23 s, well within limits.