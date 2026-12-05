All checks pass. Final solution in `solution.py`:

**Approach:** DP with state `dp[j][k]` = max coins reaching the current cell in row `i`, column `j`, having neutralized exactly `k` robbers (k ∈ {0,1,2}). Processed in-place row-by-row:
- If `coins[i][j] >= 0`: `dp[j][k] = max(above, left) + val`
- If `coins[i][j] < 0`: also allow neutralizing here, transitioning from `k-1 → k` with no coin change
- Special-cased the start cell (robber there can be neutralized for a net 0)
- Answer: `max(dp[n-1])` since neutralizations may go unused

**Verification:**
- Both samples pass (8 and 40)
- 5000 random grids (up to 5×5) match an exhaustive DFS brute force
- Edge cases: 1×1 grids (both signs)
- 500×500 random grid runs in ~0.085s — well within any time limit (O(m·n·3) time, O(n) space)