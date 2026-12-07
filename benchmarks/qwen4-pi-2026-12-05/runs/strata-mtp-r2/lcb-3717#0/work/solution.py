from typing import List
import heapq


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)

        # Step 1: cost[i] = min ops to make window nums[i..i+x-1] all equal
        # (sum of |a - median|). Sliding-window median via two heaps with
        # index-stamped entries (lazy removal, no heap surgery needed).
        costs = [0] * (n - x + 1)
        lo = []          # max-heap of (-val, idx): smaller half
        hi = []          # min-heap of (val, idx): larger half
        lo_sum = 0
        hi_sum = 0
        side = [0] * n       # 0 = in lo, 1 = in hi
        removed = [False] * n
        size_lo = 0
        size_hi = 0

        for r in range(n):
            v = nums[r]
            # clean stale tops
            while lo and removed[lo[0][1]]:
                heapq.heappop(lo)
            while hi and removed[hi[0][1]]:
                heapq.heappop(hi)
            # insert r into the appropriate half
            if not lo or v <= -lo[0][0]:
                heapq.heappush(lo, (-v, r))
                lo_sum += v
                side[r] = 0
                size_lo += 1
            else:
                heapq.heappush(hi, (v, r))
                hi_sum += v
                side[r] = 1
                size_hi += 1
            # remove departing element (window left edge)
            left = r - x + 1
            if left > 0:
                l0 = left - 1
                removed[l0] = True
                if side[l0] == 0:
                    lo_sum -= nums[l0]
                    size_lo -= 1
                else:
                    hi_sum -= nums[l0]
                    size_hi -= 1
            # clean stale tops again (a removed element may now sit at a top)
            while lo and removed[lo[0][1]]:
                heapq.heappop(lo)
            while hi and removed[hi[0][1]]:
                heapq.heappop(hi)
            # rebalance so that len(lo) == len(hi) or len(lo) == len(hi)+1
            if size_lo > size_hi + 1:
                nv, ni = heapq.heappop(lo)   # nv = -value
                heapq.heappush(hi, (-nv, ni))
                side[ni] = 1
                lo_sum += nv
                hi_sum -= nv
                size_lo -= 1
                size_hi += 1
            elif size_hi > size_lo:
                nv, ni = heapq.heappop(hi)   # nv = value
                heapq.heappush(lo, (-nv, ni))
                side[ni] = 0
                hi_sum -= nv
                lo_sum += nv
                size_hi -= 1
                size_lo += 1
            # clean again: rebalancing may expose a stale entry at a top
            while lo and removed[lo[0][1]]:
                heapq.heappop(lo)
            while hi and removed[hi[0][1]]:
                heapq.heappop(hi)
            if r >= x - 1:
                m = -lo[0][0]  # median (active items: lo holds smaller half)
                costs[left] = (m * size_lo - lo_sum) + (hi_sum - m * size_hi)

        # Step 2: DP for k disjoint windows of length x
        # f[i][j] = min cost using first i elements with j windows placed
        INF = float('inf')
        f = [[INF] * (k + 1) for _ in range(n + 1)]
        f[0][0] = 0
        for i in range(1, n + 1):
            row = f[i]
            prow = f[i - 1]
            for j in range(k + 1):
                row[j] = prow[j]
            if i >= x:
                base = f[i - x]
                c = costs[i - x]
                for j in range(1, k + 1):
                    b = base[j - 1]
                    if b != INF and b + c < row[j]:
                        row[j] = b + c
        return f[n][k]