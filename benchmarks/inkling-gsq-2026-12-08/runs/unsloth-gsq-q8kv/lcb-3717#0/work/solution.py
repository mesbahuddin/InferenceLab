import sys
from typing import List


class Fenwick:
    def __init__(self, n):
        self.n = n
        self.cnt = [0] * (n + 1)
        self.sum = [0] * (n + 1)

    def add(self, i, c, s):
        while i <= self.n:
            self.cnt[i] += c
            self.sum[i] += s
            i += i & -i

    def prefix(self, i):
        # 1-indexed inclusive
        c = 0
        s = 0
        while i > 0:
            c += self.cnt[i]
            s += self.sum[i]
            i -= i & -i
        return c, s

    def find(self, target):
        # smallest 1-indexed idx with prefix count >= target
        idx = 0
        bitmask = 1 << (self.n.bit_length() - 1)
        while bitmask:
            nxt = idx + bitmask
            if nxt <= self.n and self.cnt[nxt] < target:
                idx = nxt
                target -= self.cnt[nxt]
            bitmask >>= 1
        return idx + 1


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # coordinate compression
        uniq = sorted(set(nums))
        comp = {v: i + 1 for i, v in enumerate(uniq)}  # 1-indexed

        bit = Fenwick(len(uniq))

        # cost for each window start
        starts = n - x + 1
        window_sum = sum(nums[:x])
        for i in range(x):
            bit.add(comp[nums[i]], 1, nums[i])

        def median_cost(window_sum):
            target = (x + 1) // 2
            idx = bit.find(target)
            m = uniq[idx - 1]
            cnt_le, sum_le = bit.prefix(idx)
            cnt_lt, sum_lt = bit.prefix(idx - 1)
            cnt_gt = x - cnt_le
            sum_gt = window_sum - sum_le
            cost = m * cnt_lt - sum_lt + sum_gt - m * cnt_gt
            return cost

        cost = [0] * starts
        cost[0] = median_cost(window_sum)
        for s in range(1, starts):
            old = nums[s - 1]
            new = nums[s + x - 1]
            bit.add(comp[old], -1, -old)
            bit.add(comp[new], 1, new)
            window_sum += new - old
            cost[s] = median_cost(window_sum)

        INF = float('inf')
        dp = [[INF] * n for _ in range(k + 1)]
        dp[0] = [0] * n
        for j in range(1, k + 1):
            prev = dp[j - 1]
            curr = dp[j]
            for e in range(x - 1, n):
                s = e - x + 1
                if s == 0:
                    prior = 0 if j == 1 else INF
                else:
                    prior = prev[s - 1]
                val = prior + cost[s]
                if e >= 1 and curr[e - 1] < val:
                    val = curr[e - 1]
                curr[e] = val
        # note: curr[e] already considers prefix min via dp[j][e-1]
        ans = min(dp[k])
        return int(ans)
