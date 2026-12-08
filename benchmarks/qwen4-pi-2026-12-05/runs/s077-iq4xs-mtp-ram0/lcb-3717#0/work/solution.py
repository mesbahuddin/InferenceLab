from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # ---- prefix sums ----
        pre = [0] * (n + 1)
        for i, v in enumerate(nums):
            pre[i + 1] = pre[i] + v

        # ---- coordinate compression ----
        vals = sorted(set(nums))
        m = len(vals)
        d = {v: i + 1 for i, v in enumerate(vals)}  # 1-indexed ranks

        cnt = [0] * (m + 1)   # Fenwick of counts
        ssum = [0] * (m + 1)  # Fenwick of sums

        top = 1
        while top * 2 <= m:
            top *= 2

        half = (x + 1) // 2  # rank position of the median (lower median)

        # ---- cost of every window of length x (cost = sum of |a - median|) ----
        nw = n - x + 1
        cost = [0] * nw
        for i in range(n):
            v = nums[i]
            idx = d[v]
            while idx <= m:
                cnt[idx] += 1
                ssum[idx] += v
                idx += idx & -idx
            if i >= x:
                # element leaving the window
                out = nums[i - x]
                idx = d[out]
                while idx <= m:
                    cnt[idx] -= 1
                    ssum[idx] -= out
                    idx += idx & -idx
            if i >= x - 1:
                # Fenwick descent: find the median (half-th smallest value)
                # while returning the count/sum of all values strictly smaller.
                pos = 0
                c = 0
                s = 0
                bit = top
                while bit:
                    j = pos + bit
                    if j <= m:
                        cj = cnt[j]
                        if c + cj < half:
                            pos = j
                            c += cj
                            s += ssum[j]
                idx = pos + 1                      # rank of the median
                med = vals[idx - 1]
                med_cnt = c + cnt[idx]             # count <= median
                med_sum = s + ssum[idx]            # sum  <= median
                win_sum = pre[i + 1] - pre[i - x + 1]
                # values < median pay (med - a); values > median pay (a - med)
                cost[i - x + 1] = (med * c - s) + ((win_sum - med_sum) - med * (x - med_cnt))

        # ---- DP over prefixes ----
        # dp[j][i] = min cost using only the first i elements with j full blocks
        # dp[j][i] = min(dp[j][i-1], dp[j-1][i-x] + cost[i-x])
        INF = 1 << 60
        prev = [0] * (n + 1)  # zero blocks: cost 0 for any prefix
        for _ in range(k):
            cur = [INF] * (n + 1)
            best = INF
            p = prev
            c_ = cost
            for i in range(x, n + 1):
                cand = p[i - x] + c_[i - x]
                if cand < best:
                    best = cand
                v = cur[i - 1]
                if best < v:
                    cur[i] = best
                else:
                    cur[i] = v
            prev = cur

        return prev[n]