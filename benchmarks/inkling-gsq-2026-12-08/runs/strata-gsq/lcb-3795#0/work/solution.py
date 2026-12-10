from typing import List

class Solution:
    def minZeroArray(self, nums: List[int], queries: List[List[int]]) -> int:
        n = len(nums)
        # Precompute covering queries per index
        cover = [[] for _ in range(n)]
        for j, (l, r, v) in enumerate(queries):
            for i in range(l, r + 1):
                cover[i].append((j, v))

        ans = 0
        for i in range(n):
            need = nums[i]
            if need == 0:
                continue
            # Find earliest k such that need is a subset sum of covering query vals
            seen = {0}
            k_i = -1
            for (j, v) in cover[i]:
                new_seen = set(seen)
                for s in seen:
                    ns = s + v
                    if ns <= need and ns not in new_seen:
                        new_seen.add(ns)
                seen = new_seen
                if need in seen:
                    k_i = j + 1
                    break
            if k_i == -1:
                return -1
            if k_i > ans:
                ans = k_i
        return ans
