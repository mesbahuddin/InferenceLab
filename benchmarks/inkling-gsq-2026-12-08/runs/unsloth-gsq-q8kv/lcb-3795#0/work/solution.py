from typing import List

class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        if n == 0:
            return 0
        # bits[i]: bitset of achievable total decrements for index i (as sum of val_j
        # over chosen queries among processed prefix)
        bits = [1] * n
        min_k = [0] * n
        found = [nums[i] == 0 for i in range(n)]
        qcount = len(queries)
        for j in range(qcount):
            l, r, val = queries[j]
            for i in range(l, r + 1):
                if found[i]:
                    # still fine to skip; but bits may help other... no, once found,
                    # index i already has a valid subset; no need to track further
                    continue
                b = bits[i] | (bits[i] << val)
                # keep only bits up to nums[i]
                cap = (1 << (nums[i] + 1)) - 1
                b &= cap
                bits[i] = b
                if (b >> nums[i]) & 1:
                    min_k[i] = j + 1
                    found[i] = True
            if all(found):
                return j + 1
        if not all(found):
            return -1
        return max(min_k)
