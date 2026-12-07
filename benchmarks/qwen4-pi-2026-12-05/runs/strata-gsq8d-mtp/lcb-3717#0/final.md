Done. The solution is complete in `solution.py`:

**Approach:**
1. **Window costs** — For each of the `n-x+1` possible windows of size `x`, the minimum cost to make it constant is the sum of absolute deviations from its median. Computed for all windows in O(n log n) using a coordinate-compressed Fenwick tree that maintains a sliding-window median (k-th smallest via binary lifting) plus prefix count/sum queries.
2. **DP over exactly-k non-overlapping windows** — `dp[j][i] = min(dp[j][i-1], dp[j-1][i-x] + cost[i-x])` with `dp[0][i] = 0` and infinity for impossible states, rolling over `k` rounds → O(n·k) ≤ 1.5·10⁶ steps.

**Validation:**
- Both samples pass (`8`, `3`) ✅
- 300 random tests match a brute-force checker ✅
- Worst-case timing (n = 10⁵, x = n/2 or x = 20–30, k = 15): ~0.3–0.45 s ✅

Two bugs were caught during testing: the DP wrongly used `prev[i-1]` instead of `cur[i-1]`, and then allowed using fewer than `k` windows (zero windows trivially cost 0) — fixed by making the DP require exactly `j` windows per round with `INF` initialization.