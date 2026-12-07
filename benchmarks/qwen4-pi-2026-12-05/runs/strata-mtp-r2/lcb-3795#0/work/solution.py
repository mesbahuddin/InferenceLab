from typing import List


class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        m = len(queries)

        def feasible(k: int) -> bool:
            # For each index, its value must be expressible as a subset sum
            # of the vals of the first k queries covering it (each query used
            # at most once, but independently selectable per index since a
            # query may decrement any subset of its range).
            for i in range(n):
                target = nums[i]
                if target == 0:
                    continue
                cnt = [0] * 11
                for l, r, v in queries[:k]:
                    if l <= i <= r:
                        cnt[v] += 1
                # Bounded subset-sum with a bitset (binary splitting of counts)
                dp = 1
                mask = (1 << (target + 1)) - 1
                for v in range(1, 11):
                    c = cnt[v]
                    p = 1
                    while c > 0:
                        take = p if p < c else c
                        dp = (dp | (dp << (v * take))) & mask
                        c -= take
                        p <<= 1
                if not (dp >> target) & 1:
                    return False
            return True

        if not feasible(m):
            return -1
        if feasible(0):
            return 0
        lo, hi = 1, m
        while lo < hi:
            mid = (lo + hi) // 2
            if feasible(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo