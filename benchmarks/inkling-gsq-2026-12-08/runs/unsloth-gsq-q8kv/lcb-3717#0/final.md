Done. The solution passes both samples, 500 random brute-force-verified cases, and runs in ~0.5s on a 100k-element input.

**Approach** (`solution.py`):
- For each window of length `x`, the min operations to make it constant = `sum |a_i − median|`, computed with a coordinate-compressed Fenwick tree (count + sum) supporting sliding-window add/remove and binary-lifting median search in O(log n) per window.
- DP over exactly `k` non-overlapping subarrays: `dp[j][e]` = min cost with `j` subarrays placed within `[0, e]`, transition `dp[j][e] = min(dp[j][e-1], dp[j-1][e-x] + cost[e-x+1])` — O(n·k) total with O(1) transition per cell.

Sample checks: 8/8 and 3/3.