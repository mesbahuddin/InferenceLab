from typing import List


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # --- coordinate compression ---
        sorted_vals = sorted(set(nums))
        m = len(sorted_vals)
        rank = {v: i + 1 for i, v in enumerate(sorted_vals)}  # 1-indexed

        cnt_tree = [0] * (m + 1)  # Fenwick: counts
        sum_tree = [0] * (m + 1)  # Fenwick: sums

        def add(pos, c, s):
            i = pos
            while i <= m:
                cnt_tree[i] += c
                sum_tree[i] += s
                i += i & (-i)

        def query(pos):
            """(count, sum) of elements with compressed index <= pos"""
            c = 0
            s = 0
            i = pos
            while i > 0:
                c += cnt_tree[i]
                s += sum_tree[i]
                i -= i & (-i)
            return c, s

        bit = 1 << (m.bit_length())  # > m, for binary lifting

        def find_kth(kk):
            pos = 0
            b = bit
            while b:
                nxt = pos + b
                if nxt <= m and cnt_tree[nxt] < kk:
                    kk -= cnt_tree[nxt]
                    pos = nxt
                b >>= 1
            return pos + 1

        # --- sliding window: cost[i] = min ops to make nums[i:i+x] constant ---
        cost = [0] * (n - x + 1)
        half = (x + 1) // 2  # lower median (1-indexed)
        run_total = 0

        for i in range(n):
            v = nums[i]
            p = rank[v]
            add(p, 1, v)
            run_total += v
            if i >= x:
                ou = nums[i - x]
                add(rank[ou], -1, -ou)
                run_total -= ou
            if i >= x - 1:
                pos = find_kth(half)
                med = sorted_vals[pos - 1]
                cl, sl = query(pos)
                left_cost = med * cl - sl
                right_cost = (run_total - sl) - med * (x - cl)
                cost[i - x + 1] = left_cost + right_cost

        # --- DP: f[j][i] = min ops with exactly j windows fully inside nums[0:i] ---
        INF = float('inf')
        prev = [0] * (n + 1)  # j = 0
        for j in range(1, k + 1):
            cur = [INF] * (n + 1)
            # windows ending at index i-1 start at i-x
            for i in range(x, n + 1):
                cand = prev[i - x] + cost[i - x]
                if cand < cur[i - 1]:
                    cur[i] = cand
                else:
                    cur[i] = cur[i - 1]
            prev = cur

        return prev[n]