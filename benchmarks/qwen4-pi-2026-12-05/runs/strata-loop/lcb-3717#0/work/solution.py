from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        OFF = 1_000_001  # shifted index i = v + OFF, ranges 1..2_000_001
        R = 2_000_001

        cnt = [0] * (R + 1)
        tot = [0] * (R + 1)

        def upd(v, c):
            i = v + OFF
            sv = c * v
            while i <= R:
                cnt[i] += c
                tot[i] += sv
                i += i & (-i)

        def pref_le(v):
            # (count, sum) of values <= v
            i = v + OFF
            c = 0
            s = 0
            while i > 0:
                c += cnt[i]
                s += tot[i]
                i -= i & (-i)
            return c, s

        def kth(kk):
            # value of the kk-th smallest (1-indexed) element in the structure
            pos = 0
            rem = kk
            bit = 1 << 21  # >= R
            while bit:
                nxt = pos + bit
                if nxt <= R and cnt[nxt] < rem:
                    pos = nxt
                    rem -= cnt[nxt]
                bit >>= 1
            return pos + 1 - OFF

        m_id = x // 2  # 0-indexed median position

        cost = [0] * (n - x + 1)
        run = 0
        for i in range(n):
            v = nums[i]
            upd(v, 1)
            run += v
            if i >= x:
                o = nums[i - x]
                upd(o, -1)
                run -= o
            if i >= x - 1:
                med = kth(m_id + 1)
                cLE, sLE = pref_le(med)
                cost[i - x + 1] = med * cLE - sLE + (run - sLE) - med * (x - cLE)

        # DP: prev[i] = min ops for exactly j non-overlapping subarrays within nums[:i]
        NEG = float('inf')
        prev = [NEG] * (n + 1)
        prev[0] = 0
        for i in range(1, n + 1):
            prev[i] = prev[i - 1]
        for _ in range(k):
            cur = [NEG] * (n + 1)
            for i in range(1, n + 1):
                best = cur[i - 1]
                if i >= x:
                    p = prev[i - x]
                    if p != NEG:
                        v = p + cost[i - x]
                        if v < best:
                            best = v
                cur[i] = best
            prev = cur

        return prev[n]