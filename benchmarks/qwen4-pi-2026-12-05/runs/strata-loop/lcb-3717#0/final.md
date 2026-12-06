All tests pass. Final solution is in `solution.py`:

**Approach:**
1. **Window costs** — For each of the `n−x+1` windows of size `x`, compute the minimum operations to make all elements equal (median-based cost) using a sliding window with two Fenwick trees (counts and sums over the value range −10⁶..10⁶). The median is found via Fenwick k-th descent in O(log V), and the cost from prefix counts/sums: `O(n log V)` total.
2. **DP** — `dp[j][i]` = minimum ops for exactly `j` non-overlapping subarrays within `nums[:i]`, with `dp[j][i] = min(dp[j][i−1], dp[j−1][i−x] + cost[i−x])`, rolled over `j = 1..k`. Answer: `dp[k][n]`. Runs in `O(k·n)`.

**Validation:**
- Both samples pass (8 ✓, 3 ✓)
- 800 randomized tests cross-checked against an exhaustive-combination brute force — all match
- Edge cases (all-equal arrays, extreme values) fine
- Performance on max-size inputs (n=10⁵, x=50000/k=2; x=2/k=15): all under 1 second