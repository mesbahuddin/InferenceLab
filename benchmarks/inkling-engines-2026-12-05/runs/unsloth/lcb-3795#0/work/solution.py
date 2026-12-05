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
