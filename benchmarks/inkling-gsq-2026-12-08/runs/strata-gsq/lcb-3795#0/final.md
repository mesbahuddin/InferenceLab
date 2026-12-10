The solution is complete and verified. Here's a summary:

**Approach** (`solution.py`): The problem decouples per index. Processing queries in order, each index `i` needs a subset of queries covering it (`l_j ≤ i ≤ r_j`) whose `val_j` sum equals `nums[i]` exactly (if the total equals `nums[i]`, all intermediate values are automatically ≥ 0 since values are positive). The minimal common `k` is the maximum over indices of the minimal `k_i`, computed by a single subset-sum pass per index (reachable-sum set, early-exit once the target is reached).

**Verified:**
- All 4 samples in `samples/samples.json` pass
- 300 randomized small inputs match a brute-force BFS over remaining-value states

**Complexity:** O(Σ_i covering_i · nums[i]) — easily handles the constraints (n ≤ 10, ≤ 1000 queries, values ≤ 1000) and scales well for larger hidden tests.