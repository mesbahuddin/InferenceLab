import sys
from typing import List
from array import array

class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # coordinate-compress values
        uniq = sorted(set(nums))
        comp = {v: i + 1 for i, v in enumerate(uniq)}  # 1-indexed
        C = len(uniq)

        bit_cnt = [0] * (C + 1)
        bit_sum = [0] * (C + 1)

        def add(i, delta):
            v = uniq[i - 1]
            while i <= C:
                bit_cnt[i] += delta
                bit_sum[i] += delta * v
                i += i & -i

        def prefix_count(i):
            s = 0
            while i > 0:
                s += bit_cnt[i]
                i -= i & -i
            return s

        def prefix_sum(i):
            s = 0
            while i > 0:
                s += bit_sum[i]
                i -= i & -i
            return s

        # sliding window [0, x-1]
        for i in range(x):
            add(comp[nums[i]], 1)
        win_sum = sum(nums[:x])

        mcount = n - x + 1
        cost = [0] * mcount

        for l in range(mcount):
            r = l + x - 1
            target = x // 2 + 1
            idx = 0
            bitmask = 1 << (C.bit_length() - 1)
            while bitmask:
                nxt = idx + bitmask
                if nxt <= C and bit_cnt[nxt] < target:
                    idx = nxt
                    target -= bit_cnt[nxt]
                bitmask >>= 1
            med_idx = idx + 1
            med = uniq[med_idx - 1]
            sum_le = prefix_sum(med_idx - 1)
            cnt_le = prefix_count(med_idx - 1)
            cost[l] = win_sum - 2 * sum_le - med * x + 2 * med * cnt_le
            # slide window
            if r + 1 < n:
                win_sum -= nums[l]
                win_sum += nums[r + 1]
                add(comp[nums[l]], -1)
                add(comp[nums[r + 1]], 1)

        INF = 10**18
        # DP table dp[i][j] = min ops using indices [0, i), j subarrays
        dp = [None] * (n + 1)
        dp[0] = array('q', [0] + [INF] * k)
        # RM[j] = min over l <= i-x of (dp[l][j-1] + cost[l])
        RM = [INF] * (k + 1)

        for i in range(1, n + 1):
            # add l = i - x to RM
            l = i - x
            if l >= 0:
                row_l = dp[l]
                cl = cost[l]
                for jj in range(1, k + 1):
                    v = row_l[jj - 1] + cl
                    if v < RM[jj]:
                        RM[jj] = v
            prev = dp[i - 1]
            curr = array('q', [0] * (k + 1))
            curr[0] = 0
            for j in range(1, k + 1):
                val = prev[j]
                cand = RM[j]
                if cand < val:
                    val = cand
                curr[j] = val
            dp[i] = curr

        return dp[n][k]
