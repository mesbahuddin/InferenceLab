Done. `solution.py` is complete and verified:

**Approach** — DP over `(cell, neutralizations used)` with k ∈ {0,1,2}:
- `dp[i][j][k]` = max coins reaching `(i,j)` with k neutralizations used (1D running rows, O(1) extra space per row).
- No neutralization at `(i,j)`: `prev[k] + coins[i][j]`.
- Neutralize (only if `coins[i][j] < 0`, k ≤ 1): `prev[k] + 0`, promoted to k+1.
- Base case: `(0,0)` gains or neutralizes its own cell.

**Checks**
- Both samples pass (8 and 40).
- Brute-force cross-check on 200 random small grids — all match.
- 500×500 random grid runs in ~0.07s with no edge-case failures (including 1×1, negatives at start, 2×2).

Files:
- `solution.py` — the deliverable (contains `class Solution` with `maximumAmount`).