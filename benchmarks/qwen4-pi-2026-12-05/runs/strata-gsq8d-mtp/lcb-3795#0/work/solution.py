from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        m = len(queries)

        # bits[i] is a bitmask of the subset sums achievable at index i using
        # decrements from queries processed so far. Bits above nums[i] are
        # discarded: sums only grow, so they can never land exactly on nums[i].
        bits = [1] * n  # sum 0 is always achievable
        masks = [(1 << (nums[i] + 1)) - 1 for i in range(n)]

        def all_zero_reachable() -> bool:
            for i in range(n):
                if not (bits[i] >> nums[i]) & 1:
                    return False
            return True

        if all_zero_reachable():
            return 0

        for k, (l, r, val) in enumerate(queries, start=1):
            for i in range(l, r + 1):
                bits[i] = (bits[i] | (bits[i] << val)) & masks[i]
            if all_zero_reachable():
                return k

        return -1