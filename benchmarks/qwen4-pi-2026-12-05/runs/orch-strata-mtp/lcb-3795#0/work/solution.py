from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        ans = 0
        for i, t in enumerate(nums):
            if t == 0:
                continue
            bits = 1  # bit s set means sum s reachable
            mask = (1 << (t + 1)) - 1
            found = -1
            for j, (l, r, val) in enumerate(queries):
                if l <= i <= r:
                    bits = (bits | (bits << val)) & mask
                    if (bits >> t) & 1:
                        found = j + 1
                        break
            if found == -1:
                return -1
            if found > ans:
                ans = found
        return ans
