Samples pass and edge cases check out. Done.

**Solution in `solution.py`**: DP over cells with `dp[i][j][k]` = maximum coins reaching `(i,j)` using at most `k` neutralizations (k = 0..2). For each cell, transitions come from top/left; for a negative cell, the robot may either take the robbery (gain `coins[i][j]`) or neutralize (gain 0, spending one neutralization). Answer is `max(dp[m-1][n-1][k])`.

- Complexity: `O(3 * m * n)` time, `O(3 * m * n)` memory — well within limits for 500×500.
- Samples: `8` and `40` both match; edge cases (single cell, all-negative row) verified too.