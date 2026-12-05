import heapq
from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        INF = float('inf')

        # cost[s] = min ops to make nums[s:s+x] all equal (target = window median)
        cost = [0] * (n - x + 1)
        small = []  # max-heap (lower half), store negated
        large = []  # min-heap (upper half)
        del_s = {}
        del_l = {}
        sum_s = 0
        sum_l = 0
        sz_s = 0
        sz_l = 0

        def clean():
            while small and small[0] in del_s:
                d = del_s[small[0]]
                if d > 1:
                    del_s[small[0]] = d - 1
                else:
                    del del_s[small[0]]
                heapq.heappop(small)
            while large and large[0] in del_l:
                d = del_l[large[0]]
                if d > 1:
                    del_l[large[0]] = d - 1
                else:
                    del del_l[large[0]]
                heapq.heappop(large)

        for i, v in enumerate(nums):
            # insert v
            clean()
            if sz_s == 0 or v <= -small[0]:
                heapq.heappush(small, -v)
                sum_s += v
                sz_s += 1
            else:
                heapq.heappush(large, v)
                sum_l += v
                sz_l += 1
            # remove outgoing element once window is full
            if i >= x:
                out = nums[i - x]
                clean()
                if out <= -small[0]:
                    del_s[-out] = del_s.get(-out, 0) + 1
                    sum_s -= out
                    sz_s -= 1
                else:
                    del_l[out] = del_l.get(out, 0) + 1
                    sum_l -= out
                    sz_l -= 1
            # rebalance
            while sz_s > sz_l + 1:
                clean()
                m = -small[0]
                heapq.heappop(small)
                sz_s -= 1
                sum_s -= m
                heapq.heappush(large, m)
                sum_l += m
                sz_l += 1
            while sz_l > sz_s:
                clean()
                m = large[0]
                heapq.heappop(large)
                sz_l -= 1
                sum_l -= m
                heapq.heappush(small, -m)
                sum_s += m
                sz_s += 1
            if i >= x - 1:
                clean()
                med = -small[0]
                cost[i - x + 1] = (sum_l - sz_l * med) + (sz_s * med - sum_s)

        # DP: D[j][i] = min ops using j full-length equal-blocks within nums[:i]
        # M[j][i] = min over s <= i of D[j][s] + cost[s]
        Dprev = [0] * (n + 1)  # row j = 0
        Mprev = [INF] * (n + 1)
        run = INF
        for s in range(n - x + 1):
            run = min(run, Dprev[s] + cost[s])
            Mprev[s] = run
        Mprev[n] = run

        for j in range(1, k + 1):
            Dcur = [INF] * (n + 1)
            Mcur = [INF] * (n + 1)
            run = INF
            for i in range(1, n + 1):
                val = Dcur[i - 1]
                if i >= x:
                    cand = Mprev[i - x]
                    if cand < val:
                        val = cand
                Dcur[i] = val
                if i <= n - x:
                    t = val + cost[i]
                    if t < run:
                        run = t
                Mcur[i] = run
            Dprev = Dcur
            Mprev = Mcur

        return Dprev[n]