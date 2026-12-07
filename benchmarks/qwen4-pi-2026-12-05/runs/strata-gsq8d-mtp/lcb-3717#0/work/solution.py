from typing import List

class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        m = n - x + 1  # number of possible window starts

        # ---- Compute cost[i]: min ops to make nums[i:i+x] all equal ----
        # Optimal target value is the median; cost = sum |a - median|.
        # Use a Fenwick tree (coordinate compressed) for a sliding-window median.
        vals = sorted(set(nums))
        V = len(vals)
        rank = {v: i + 1 for i, v in enumerate(vals)}  # 1-indexed
        cnt = [0] * (V + 1)
        tot = [0] * (V + 1)

        def add(val, d):
            i = rank[val]
            dv = d * val
            while i <= V:
                cnt[i] += d
                tot[i] += dv
                i += i & -i

        high_bit = 1 << (V.bit_length() - 1)

        def kth(kth_smallest):
            idx = 0
            bit = high_bit
            while bit:
                nxt = idx + bit
                if nxt <= V and cnt[nxt] < kth_smallest:
                    idx = nxt
                    kth_smallest -= cnt[nxt]
                bit >>= 1
            return vals[idx]  # vals is 0-indexed; BIT position idx+1

        def prefix(p):
            c = s = 0
            while p > 0:
                c += cnt[p]
                s += tot[p]
                p -= p & -p
            return c, s

        for j in range(x):
            add(nums[j], 1)
        window_sum = sum(nums[:x])

        med_idx = (x + 1) // 2  # lower median (minimizes sum of abs deviations)
        cost = [0] * m
        for i in range(m):
            if i > 0:
                out = nums[i - 1]
                add(out, -1)
                window_sum -= out
                inn = nums[i + x - 1]
                add(inn, 1)
                window_sum += inn
            med = kth(med_idx)
            c1, s1 = prefix(rank[med] - 1)  # values < med
            c2 = x - c1
            s2 = window_sum - s1            # values >= med
            cost[i] = med * c1 - s1 + s2 - med * c2

        # ---- DP: pick k non-overlapping windows minimizing total cost ----
        # prev[i] = min cost using exactly j-1 windows within first i elements
        INF = float('inf')
        prev = [0] * (n + 1)  # j = 0: zero windows fit anywhere, cost 0
        for _ in range(k):
            cur = [INF] * (n + 1)
            for i in range(x, n + 1):
                cand = prev[i - x] + cost[i - x]
                if cur[i - 1] < cand:
                    cand = cur[i - 1]
                cur[i] = cand
            prev = cur
        return prev[n]