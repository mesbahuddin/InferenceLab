from typing import List
from bisect import bisect_left


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)

        def possible(k: int) -> bool:
            diff = [0] * (n + 1)
            for i in range(k):
                l, r, val = queries[i]
                diff[l] += val
                diff[r + 1] -= val
            cover = 0
            for i in range(n):
                cover += diff[i]
                if nums[i] - cover > 0:
                    return False
            return True

        if not possible(len(queries)):
            return -1
        return bisect_left(range(len(queries) + 1), True, key=possible)