All tests pass — both correctness and performance. The solution is complete.

**Summary of approach:**

1. **Window cost computation**: For each window of size `x`, the minimum cost to make all elements equal equals the sum of absolute differences from the median. I use a Fenwick tree indexed by value to efficiently slide the window and compute costs in O(log V) per position.

2. **DP for non-overlapping windows**: `dp[j][i]` = min cost using `j` non-overlapping windows from the first `i` elements. Transition: either skip position `i-1` or place a window at `[i-x, i-1]`.

**Complexity**: O(n log V + n·k) where V is the value range — well within limits for the given constraints.