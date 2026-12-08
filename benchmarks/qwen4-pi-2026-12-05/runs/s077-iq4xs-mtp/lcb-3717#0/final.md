All tests pass and performance is well within limits. Done.

## Summary

**`solution.py`** solves the problem in two phases:

1. **Window costs** — `cost[i]` = minimum operations to make `nums[i:i+x]` constant = sum of absolute deviations from the median. Computed for all windows in one sliding-window pass using two Fenwick trees (coordinate-compressed counts and sums), with the median found via binary lifting on the count tree. Cost = `(med·count≤med − sum≤med) + (rest_sum − med·count>med)`.

2. **DP** — `f[j][i]` = min ops using exactly `j` non-overlapping windows within `nums[0:i]`:
   - `f[j][i] = min(f[j][i-1], f[j-1][i-x] + cost[i-x])` (a window ending at index `i-1` must start at `i-x`), with `INF` for infeasible states. Answer: `f[k][n]`.

Complexity: O(n·log(range) + n·k) time, O(n) space.

Verification:
- Both samples pass (8, 3)
- 1000 random tests match a brute-force reference
- Worst-case inputs (n=10⁵, k=15) run in ≤ 0.45s