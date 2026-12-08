Done. **`solution.py`** contains the completed solution:

**Approach** — memoized DFS over states `(r, c, direction, turned)`:
- Starting from each cell containing `1`, walk along one of 4 diagonal directions, requiring the sequence `1, 2, 0, 2, 0, ...` (expected next value is `0` after a `2`, else `2`).
- At each cell, either continue straight or (only once, per path) make a clockwise 90° turn, mapped as `(dr, dc) → (dc, -dr)` — verified against both sample explanations (e.g. bottom-right → bottom-left in Example 1).
- Memoization keeps total states at O(n·m·8), so it runs fast: worst-case 500×500 stress tests completed in ~0.5s.

**Verification:**
- All 4 samples in `samples/samples.json` pass ✓
- Matched a clockwise-constrained brute force on 5000 random small grids (1–5 × 1–5) ✓
- Stress-tested on dense/random/all-same 500×500 grids — correct and fast ✓