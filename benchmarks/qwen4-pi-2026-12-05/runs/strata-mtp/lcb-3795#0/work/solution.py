from typing import List
from bisect import bisect_left


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)

        def feasible(k: int) -> bool:
            diff = [0] * (n + 1)
            for i in range(k):
                l, r, val = queries[i]
                diff[l] += val
                diff[r + 1] -= val
            total = 0
            for i in range(n):
                total += diff[i]
                if total < nums[i]:
                    return False
            return True

        if not feasible(len(queries)):
            return -1
        lo, hi = 0, len(queries)
        while lo < hi:
            mid = (lo + hi) // 2
            if feasible(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
