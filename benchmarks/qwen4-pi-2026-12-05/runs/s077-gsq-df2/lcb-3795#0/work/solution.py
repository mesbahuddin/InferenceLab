from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)

        # k = 0 is allowed: if nums is already a zero array.
        if all(x == 0 for x in nums):
            return 0

        cov = [0] * n
        # Count indices still needing decrement (nums[i] > 0, not yet covered).
        unsatisfied = sum(1 for x in nums if x > 0)

        for k, (l, r, val) in enumerate(queries, 1):
            for i in range(l, r + 1):
                before = cov[i]
                cov[i] = before + val
                if before < nums[i] <= cov[i]:
                    unsatisfied -= 1
            if unsatisfied == 0:
                return k

        return -1