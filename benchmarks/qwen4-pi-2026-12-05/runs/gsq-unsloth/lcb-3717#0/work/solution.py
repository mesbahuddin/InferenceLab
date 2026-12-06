from typing import List

class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        OFF = 10**6
        M = 2 * OFF + 1
        cnt = [0] * (M + 1)
        sm = [0] * (M + 1)

        def add(idx, v, s):
            i = idx + 1
            while i <= M:
                cnt[i] += v
                sm[i] += s
                i += i & -i

        def cnt_prefix(idx):  # count of values with 0-based index <= idx
            if idx < 0:
                return 0
            i = idx + 1
            s = 0
            while i > 0:
                s += cnt[i]
                i -= i & -i
            return s

        def sum_prefix(idx):  # sum of values with 0-based index <= idx
            if idx < 0:
                return 0
            i = idx + 1
            s = 0
            while i > 0:
                s += sm[i]
                i -= i & -i
            return s

        TOP = 1 << (M.bit_length())

        def kth(kk):  # 0-based value index of the kk-th smallest element
            pos = 0
            bitmask = TOP
            while bitmask:
                nxt = pos + bitmask
                if nxt <= M and cnt[nxt] < kk:
                    pos = nxt
                    kk -= cnt[nxt]
                bitmask >>= 1
            return pos

        # cost[l] = min ops to make window nums[l..l+x-1] all equal
        cost = [0] * (n - x + 1)
        total = 0
        for i in range(x):
            total += nums[i]
            add(nums[i] + OFF, 1, nums[i])
        for l in range(n - x + 1):
            m = kth((x + 1) // 2) - OFF
            cl = cnt_prefix(m - 1 + OFF)
            sl = sum_prefix(m - 1 + OFF)
            cost[l] = 2 * m * cl - 2 * sl + total - m * x
            if l + x < n:
                total += nums[l + x] - nums[l]
                add(nums[l] + OFF, -1, -nums[l])
                add(nums[l + x] + OFF, 1, nums[l + x])

        INF = float('inf')
        # rows[i][j] = min ops using first i elements with j subarrays
        rows = [[0] + [INF] * k for _ in range(n + 1)]
        for i in range(1, n + 1):
            row = rows[i]
            prev = rows[i - 1]
            for j in range(1, k + 1):
                row[j] = prev[j]
            if i >= x:
                base = rows[i - x]
                c = cost[i - x]
                for j in range(1, k + 1):
                    v = base[j - 1] + c
                    if v < row[j]:
                        row[j] = v
        return rows[n][k]