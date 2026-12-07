from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        m = len(queries)

        if not any(nums):
            return 0

        def ok(k: int) -> bool:
            # For each index, collect counts of each val among first k queries
            # covering it, then check exact subset-sum (bounded knapsack) for nums[i].
            for i in range(n):
                target = nums[i]
                counts = [0] * 11
                for l, r, v in queries[:k]:
                    if l <= i <= r:
                        counts[v] += 1
                # bounded subset-sum via bitset with binary splitting
                mask = 1
                for v in range(1, 11):
                    c = min(counts[v], target // v)
                    p = 1
                    while p <= c:
                        mask |= mask << (p * v)
                        c -= p
                        p <<= 1
                    if c > 0:
                        mask |= mask << (c * v)
                    if (mask >> target) & 1:
                        break
                else:
                    if not (mask >> target) & 1:
                        return False
            return True

        lo, hi = 0, m
        if not ok(m):
            return -1
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo