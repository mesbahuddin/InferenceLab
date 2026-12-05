from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        m = len(queries)

        # collect covering queries (in order) for each index
        covering = [[] for _ in range(n)]
        for qi, q in enumerate(queries):
            l, r, v = q
            for i in range(l, r + 1):
                covering[i].append((qi, v))

        max_k = 0
        for i in range(n):
            target = nums[i]
            if target == 0:
                continue
            mask = (1 << (target + 1)) - 1
            bits = 1  # sum 0 reachable
            found = -1
            for qi, v in covering[i]:
                bits = (bits | (bits << v)) & mask
                if bits & (1 << target):
                    found = qi + 1
                    break
            if found == -1:
                return -1
            if found > max_k:
                max_k = found
        return max_k
