Done. `solution.py` is complete and verified.

**Approach:**

1. **Window costs** — For each length-`x` window, the minimum ops to equalize it is the sum of absolute deviations from its median. I compute all window medians with a Fenwick tree (BIT) over coordinate-compressed values, tracking counts and sums. Each step slides the window in/out (O(log n)) and finds the median via BIT binary-lifting (`bit_kth`), then the cost is `median·(cnt_less − cnt_greater) + sum_greater − sum_less`.

2. **DP over k windows** — `dp[j][i]` = min ops placing `j` non-overlapping windows inside the first `i` elements:
   `dp[j][i] = min(dp[j][i-1], min over window-ends e ≤ i of dp[j-1][e-x] + cost[e])`.
   The inner min is a monotonic-deque sliding-window minimum, giving O(n) per layer.

**Complexity:** O(n log n + k·n) time, O(n) space — handles n = 10⁵, k = 15 comfortably (~0.6 s worst case in Python).

**Verification:**
- Both samples pass (8 and 3).
- 300 random small cases match a brute-force checker (all combinations of non-overlapping windows).
- Large stress inputs (n = 10⁵, various x/k) run fast.

Two bugs caught during testing: I initially used the global array sum instead of the running window sum in the cost formula, and initialized DP layers to 0 instead of ∞ (windows are impossible when fewer elements than `j·x` are available).