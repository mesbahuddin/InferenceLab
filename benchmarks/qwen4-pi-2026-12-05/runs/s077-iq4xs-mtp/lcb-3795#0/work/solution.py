from typing import List
from bisect import bisect_left


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)

        def feasible(k: int) -> bool:
            # diff array: how much each index can be decremented using first k queries
            diff = [0] * (n + 1)
            for i in range(k):
                l, r, val = queries[i]
                diff[l] += val
                diff[r + 1] -= val
            cover = 0
            for i in range(n):
                cover += diff[i]
                if cover < nums[i]:
                    return False
            return True

        if not feasible(len(queries)):
            return -1
        return bisect_left(range(len(queries) + 1), True, key=feasible)