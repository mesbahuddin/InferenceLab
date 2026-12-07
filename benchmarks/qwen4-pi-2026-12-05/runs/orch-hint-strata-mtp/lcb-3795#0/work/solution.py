from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        m = len(queries)
        ans = 0
        for i in range(n):
            target = nums[i]
            if target == 0:
                continue  # zeroed at k = 0
            # reachable[j] == True iff j is a subset sum of the vals of the
            # covering queries seen so far. Tracked as a bitmask over 0..target.
            mask = 1
            limit = (1 << (target + 1)) - 1
            bit = 1 << target
            first_k = -1
            for k in range(1, m + 1):
                l, r, val = queries[k - 1]
                if l <= i <= r:
                    mask = (mask | (mask << val)) & limit
                    if mask & bit:
                        first_k = k
                        break
            if first_k == -1:
                return -1
            ans = max(ans, first_k)
        return ans