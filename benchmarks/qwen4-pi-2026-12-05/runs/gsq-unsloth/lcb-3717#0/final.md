Done. Both samples pass, 300 random tests match a brute-force reference, and a worst-case input (n=10⁵, k=15) runs in ~0.6s.

**Approach** (`solution.py`):
1. **Window costs**: For each window of size `x`, the min ops to make all elements equal is the sum of |a − median|. I compute the sliding-window median in O(log V) using two Fenwick trees (counts + sums over values in [-10⁶, 10⁶]), with binary lifting to find the k-th smallest. Cost formula: `2·m·countLess − 2·sumLess + totalSum − m·x`.
2. **DP**: `rows[i][j]` = min ops using the first `i` elements with `j` non-overlapping subarrays: `rows[i][j] = min(rows[i-1][j], rows[i-x][j-1] + cost[i-x])`. Answer: `rows[n][k]`.

Overall complexity: O(n log V + n·k).