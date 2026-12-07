from typing import List

class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        # vals[i] = vals of queries covering index i, in query order.
        # Each query independently picks any subset of its range, so index i can
        # be zeroed iff nums[i] is a subset sum of vals[i] (choices are independent
        # across indices).
        vals = [[] for _ in range(n)]
        for qi, (l, r, v) in enumerate(queries):
            for i in range(l, r + 1):
                vals[i].append((qi, v))

        def feasible(k: int) -> bool:
            for i in range(n):
                target = nums[i]
                if target == 0:
                    continue
                bits = 1  # bit s set <=> sum s reachable
                for qi, v in vals[i]:
                    if qi >= k:
                        break
                    bits |= bits << v
                    if (bits >> target) & 1:
                        break
                if not (bits >> target) & 1:
                    return False
            return True

        q = len(queries)
        if not feasible(q):
            return -1
        lo, hi = 0, q
        while lo < hi:
            mid = (lo + hi) // 2
            if feasible(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo