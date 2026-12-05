from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # ---- Compute cost[i]: min ops to make nums[i..i+x-1] all equal ----
        # Cost = sum of absolute deviations from the median.
        # Use a Fenwick tree over compressed values to get, for each sliding
        # window, the median value, count of elements <= median, and their sum.
        cost = [0] * (n - x + 1)

        vals = sorted(set(nums))
        m = len(vals)
        rank = {v: i + 1 for i, v in enumerate(vals)}  # 1-based index

        cnt = [0] * (m + 1)   # Fenwick tree of counts
        sm = [0] * (m + 1)    # Fenwick tree of sums (value * count)

        def add(idx, v, delta):
            i = idx
            while i <= m:
                cnt[i] += delta
                sm[i] += v
                i += i & (-i)

        def pref(idx):
            # returns (count, sum) of elements with compressed index <= idx
            c = 0
            s = 0
            i = idx
            while i > 0:
                c += cnt[i]
                s += sm[i]
                i -= i & (-i)
            return c, s

        def find_kth(kk):
            # smallest compressed index whose prefix count >= kk
            pos = 0
            bit = 1
            while bit * 2 <= m:
                bit *= 2
            while bit > 0:
                npos = pos + bit
                if npos <= m and cnt[npos] < kk:
                    kk -= cnt[npos]
                    pos = npos
                bit //= 2
            return pos + 1

        def window_cost():
            # median = lower median, rank (x+1)//2
            kr = (x + 1) // 2
            midx = find_kth(kr)
            med = vals[midx - 1]
            cnt_le, sum_le = pref(midx)
            total_sum = running[0]
            # sum|a - med| = (cnt_le*med - sum_le) + ((total_sum - sum_le) - (x - cnt_le)*med)
            return (cnt_le * med - sum_le) + ((total_sum - sum_le) - (x - cnt_le) * med)

        running = [0]  # sum of current window

        for i in range(n):
            if i >= x:
                add(rank[nums[i - x]], -nums[i - x], -1)
                running[0] -= nums[i - x]
            add(rank[nums[i]], nums[i], 1)
            running[0] += nums[i]
            if i >= x - 1:
                cost[i - x + 1] = window_cost()

        # ---- DP: choose k non-overlapping windows ----
        INF = float("inf")
        # dp[i][j] = min ops using first i elements with j complete windows
        dp = [[INF] * (k + 1) for _ in range(n + 1)]
        dp[0][0] = 0
        for i in range(1, n + 1):
            prev = dp[i - 1]
            cur = dp[i]
            for j in range(k + 1):
                cur[j] = prev[j]
            if i >= x:
                base = dp[i - x]
                c = cost[i - x]
                for j in range(1, k + 1):
                    v = base[j - 1]
                    if v != INF:
                        v += c
                        if v < cur[j]:
                            cur[j] = v
        return dp[n][k]