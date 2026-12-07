from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        INF = float('inf')

        # --- Fenwick trees over value range [-10^6, 10^6] ---
        # idx = v + OFF  (v=-10^6 -> 1, v=10^6 -> 2000001)
        OFF = 1000001
        SZ = 2000001
        TSZ = (1 << 21)  # tree arrays sized to next power of two for safe descent
        TOPBIT = 1 << 20  # largest power of two <= SZ

        cnt = [0] * (TSZ + 1)   # Fenwick of counts
        sm = [0] * (TSZ + 1)    # Fenwick of sums
        valcnt = [0] * (SZ + 2)  # point counts, O(1) lookup of median multiplicity
        total = 0              # sum of current window values

        kk = (x + 1) // 2  # rank of the (lower) median used for cost

        # Fill Fenwick for a value v with multiplicity change c (+1/-1), inline-able.
        # (kept as a small function for clarity; still fast enough)
        def add_val(v, c):
            nonlocal total
            i = v + OFF
            valcnt[i] += c
            total += c * v
            s = c * v
            while i <= TSZ:
                cnt[i] += c
                sm[i] += s
                i += i & -i

        # build first window
        for j in range(x):
            add_val(nums[j], 1)

        dp_rows = [None] * (n + 1)
        base = [0] + [INF] * k
        dp_rows[0] = base
        for i in range(1, x):
            dp_rows[i] = base  # dp[i][j>=1] = INF; safe: rows are never mutated

        rng = range(x - 1, n)
        for end in rng:
            if end >= x:
                add_val(nums[end], 1)
                add_val(nums[end - x], -1)

            # Cost of window [end-x+1 .. end] made all-equal to median med:
            #   cost = sum_{v>med}(v-med) + sum_{v<med}(med-v)
            # Find med via Fenwick descent on cnt; accumulate sum and count of
            # all elements strictly below med (skipped nodes).
            pos = 0
            rem = kk
            below_sum = 0
            below_cnt = 0
            bit = TOPBIT
            while bit:
                np = pos + bit
                c = cnt[np]
                if c < rem:
                    rem -= c
                    below_sum += sm[np]
                    below_cnt += c
                    pos = np
                bit >>= 1
            med = pos + 1 - OFF  # median value
            # cost = total - 2*below_sum - (x - 2*below_cnt) * med
            cost = total - 2 * below_sum - (x - 2 * below_cnt) * med

            i = end + 1
            p = dp_rows[i - x]          # dp[i-x][*]
            row = dp_rows[i - 1][:]     # dp[i][*] starts as dp[i-1][*]
            for j in range(1, k + 1):
                v = p[j - 1] + cost
                if v < row[j]:
                    row[j] = v
            dp_rows[i] = row

        return dp_rows[n][k]