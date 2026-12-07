from typing import List
from collections import deque


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # ---- Fenwick tree over compressed values for sliding-window medians ----
        vals = sorted(set(nums))
        rank = {v: i + 1 for i, v in enumerate(vals)}  # 1-indexed

        size = len(vals)
        cnt = [0] * (size + 1)
        fsum = [0] * (size + 1)

        def bit_add(i, dc, ds):
            while i <= size:
                cnt[i] += dc
                fsum[i] += ds
                i += i & -i

        def bit_query(i):
            c = s = 0
            while i > 0:
                c += cnt[i]
                s += fsum[i]
                i -= i & -i
            return c, s

        top_bit = 1 << size.bit_length()

        def bit_kth(target):
            """Smallest prefix index with count >= target; returns (idx, cntPrefix, sumPrefix)."""
            pos = 0
            c = s = 0
            step = top_bit
            while step:
                nxt = pos + step
                if nxt <= size and c + cnt[nxt] < target:
                    pos = nxt
                    c += cnt[nxt]
                    s += fsum[nxt]
                step >>= 1
            return pos + 1, c, s

        # cost[i] = min ops to make nums[i-x .. i-1] all equal (i from x to n)
        cost = [0] * (n + 1)
        window_sum = 0
        half = (x + 1) // 2  # lower median position
        for i in range(1, n + 1):
            bit_add(rank[nums[i - 1]], 1, nums[i - 1])
            window_sum += nums[i - 1]
            if i > x:
                out = nums[i - x - 1]
                bit_add(rank[out], -1, -out)
                window_sum -= out
            if i >= x:
                p, cnt_le, sum_le = bit_kth(half)
                m = vals[p - 1]
                cnt_less, sum_less = bit_query(p - 1)
                cnt_greater = x - cnt_le
                sum_greater = window_sum - sum_le
                cost[i] = m * (cnt_less - cnt_greater) + sum_greater - sum_less

        # ---- DP: dp[j][i] = min ops using j windows fully inside first i elements ----
        INF = float('inf')
        prev = [0] * (n + 1)  # dp[0][i] = 0
        for _ in range(k):
            cur = [INF] * (n + 1)
            dq = deque()  # monotonic deque of (end_index, value), values increasing
            for i in range(x, n + 1):
                g = prev[i - x] + cost[i]
                if g < INF:
                    while dq and dq[-1][1] >= g:
                        dq.pop()
                    dq.append((i, g))
                best = dq[0][1] if dq else INF
                cur[i] = cur[i - 1] if cur[i - 1] <= best else best
            prev = cur
        return prev[n]