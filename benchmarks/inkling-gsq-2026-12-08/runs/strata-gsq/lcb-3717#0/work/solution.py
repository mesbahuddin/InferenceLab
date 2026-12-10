from typing import List

class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        m = n - x + 1  # number of possible segment start positions
        if m <= 0:
            return 0

        # Compress values
        uniq = sorted(set(nums))
        comp = {v: i + 1 for i, v in enumerate(uniq)}
        size = len(uniq)

        class Fenwick:
            __slots__ = ('s', 't')
            def __init__(self, s):
                self.s = s
                self.t = [0] * (s + 1)
            def add(self, i, d):
                while i <= self.s:
                    self.t[i] += d
                    i += i & (-i)
            def sum(self, i):
                r = 0
                while i > 0:
                    r += self.t[i]
                    i -= i & (-i)
                return r

        cnt = Fenwick(size)
        sums = Fenwick(size)

        # Initial window s = 0
        for i in range(x):
            v = nums[i]
            cnt.add(comp[v], 1)
            sums.add(comp[v], v)
        total_sum = sum(nums[:x])

        target = (x + 1) // 2  # lower median target count
        cost = [0] * m

        for s in range(m):
            # find smallest compressed index with prefix count >= target
            pos = 0
            acc = 0
            bit = 1 << (size.bit_length() - 1)
            while bit:
                nxt = pos + bit
                if nxt <= size and acc + cnt.t[nxt] < target:
                    acc += cnt.t[nxt]
                    pos = nxt
                bit >>= 1
            idx = pos + 1
            v = uniq[idx - 1]
            prefix_cnt = cnt.sum(idx)
            prefix_sum = sums.sum(idx)
            c = v * (2 * prefix_cnt - x) - 2 * prefix_sum + total_sum
            cost[s] = c
            # slide window
            if s + 1 < m:
                rm = nums[s]
                ri = comp[rm]
                cnt.add(ri, -1)
                sums.add(ri, -rm)
                add_i = s + x
                av = nums[add_i]
                ai = comp[av]
                cnt.add(ai, 1)
                sums.add(ai, av)
                total_sum += av - rm

        # DP over number of segments
        # dp[s] = min cost for t segments, last segment starting at s
        dp_prev = cost  # t = 1
        if k == 1:
            return min(cost)
        NEG = float('inf')
        for t in range(2, k + 1):
            dp_cur = [NEG] * m
            running = NEG
            ptr = 0
            for s in range(m):
                limit = s - x
                while ptr <= limit:
                    v = dp_prev[ptr]
                    if v < running:
                        running = v
                    ptr += 1
                if running < NEG:
                    dp_cur[s] = cost[s] + running
            dp_prev = dp_cur
        return min(dp_prev)
