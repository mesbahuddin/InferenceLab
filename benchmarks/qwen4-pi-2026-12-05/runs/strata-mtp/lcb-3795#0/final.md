All 4 samples pass. 

**Solution** (`solution.py`): Binary search on the answer `k` (0 to len(queries)). For each candidate `k`, build a difference array from the first `k` queries, compute prefix sums, and check that each index gets at least `nums[i]` worth of decrements. If even using all queries fails, return -1.

Complexity: O((n + q) log q), which handles the hidden tests' larger inputs easily (the binary search invariant holds because more queries never reduce total available decrements per index).