All 4 samples pass. `solution.py` is ready.

**Approach:** For each index `i` independently, track a reachable-sums bitset of total decrements achievable from the processed prefix of queries (only queries covering `i`). Using Python ints as bitsets, each query is `bits |= bits << val`, masked to `<= nums[i]`. Since index choices are independent across a query's subset, the minimum common `k` is simply the max over indices of the first prefix in which `nums[i]` becomes reachable; feasibility is monotone in `k`. The function returns `-1` if any index never becomes reachable, else `max(min_k)` (early exit once all found).

Complexity: `O(Q * n * word-ops)` — with `Q <= 1000`, `n <= 10` and bitsets capped at `nums[i] <= 1000`, this is well within limits.