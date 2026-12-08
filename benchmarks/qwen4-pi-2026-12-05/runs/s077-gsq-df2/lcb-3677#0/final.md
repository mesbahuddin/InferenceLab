All tests pass. The task is complete.

## Summary

**Deliverable:** `solution.py` — solves the "grid robot with robber neutralization" problem (LeetCode 3416-style).

**Approach:** DP over rows with state `(k)` = number of neutralizations used (0, 1, 2). For each cell `(i, j)` with value `v`:
- `prev[k]` = best profit reaching the cell from above or left with budget `k`
- If `v >= 0`: `dp[k][j] = prev[k] + v`
- If `v < 0`: either get robbed (`prev[k] + v`) or neutralize using one charge (`prev[k-1]`, gain 0)

**Complexity:** O(m·n·3) time, O(n) space with rolling rows — the 500×500 case runs in ~0.16s.

**Validation:**
- Both samples match (`8` and `40`)
- 3000 randomized grids verified against an independent brute-force path enumerator (which enumerates all monotone paths and optimally skips the 2 largest-magnitude robbers) — all match
- Edge cases correct: `[[-1]] → 0`, `[[1]] → 1`, `[[-1,-1,-1]] → -1`

Final `solution.py`:

```python
from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float('-inf')
        # dp[k][j]: best profit reaching cell (i, j) using at most k neutralizations
        dp = [[NEG] * n for _ in range(3)]
        for i in range(m):
            ndp = [[NEG] * n for _ in range(3)]
            for j in range(n):
                v = coins[i][j]
                if i == 0 and j == 0:
                    prev = [0, 0, 0]
                else:
                    prev = [NEG] * 3
                    for k in range(3):
                        if i > 0 and dp[k][j] > prev[k]:
                            prev[k] = dp[k][j]
                        if j > 0 and ndp[k][j - 1] > prev[k]:
                            prev[k] = ndp[k][j - 1]
                if prev[0] == NEG:
                    continue
                for k in range(3):
                    if v >= 0:
                        ndp[k][j] = prev[k] + v
                    else:
                        ndp[k][j] = prev[k] + v  # robbed here
                        if k > 0 and prev[k - 1] > NEG:
                            ndp[k][j] = max(ndp[k][j], prev[k - 1])  # neutralized here
            dp = ndp
        return dp[2][n - 1]
```