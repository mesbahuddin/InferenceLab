from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        # Each index is independent: find the earliest k such that nums[i]
        # is a subset sum of the vals of the first k queries covering i.
        ans = 0
        for i, target in enumerate(nums):
            if target == 0:
                continue
            mask = (1 << (target + 1)) - 1
            reach = 1
            goal = 1 << target
            found = -1
            for k, (l, r, v) in enumerate(queries):
                if l <= i <= r:
                    reach = (reach | (reach << v)) & mask
                    if reach & goal:
                        found = k + 1
                        break
            if found == -1:
                return -1
            ans = max(ans, found)
        return ans
