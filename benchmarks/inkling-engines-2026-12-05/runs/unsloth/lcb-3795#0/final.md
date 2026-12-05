Done. `solution.py` is written and all 4 samples pass.

**Approach:** Process queries in order. For each query `[l, r, val]`, greedily decrement every index `i` in `[l, r]` with `nums[i] >= val` by `val`. Greedy is optimal: decrementing an eligible index never hurts (it only lowers the remaining target and later queries are unaffected), so the state componentwise dominates any other strategy's state after each prefix of queries — giving the earliest possible all-zero point. After each query, check if all elements are 0; return `k+1` or `-1`.

Complexity: `O(queries.length * n)` ≈ 10⁴ operations.

```python
from typing import List

class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        a = list(nums)
        for k, (l, r, val) in enumerate(queries):
            for i in range(l, r + 1):
                if a[i] >= val:
                    a[i] -= val
            if all(x == 0 for x in a):
                return k + 1
        return -1
```