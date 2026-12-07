from typing import List
import heapq


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        m = n - x + 1  # number of possible window start positions

        # Sliding-window median via two heaps with lazy deletion,
        # computing per-window cost = sum |a_i - median| in O(log x) amortized.
        cost = [0] * m
        low = []    # max-heap of (-value, index)
        high = []   # min-heap of (value, index)
        heap_of = [0] * n  # which heap the element currently belongs to
        alive = [False] * n
        sum_low = 0
        sum_high = 0
        len_low = 0
        len_high = 0
        heappush = heapq.heappush
        heappop = heapq.heappop

        for i in range(n):
            v = nums[i]
            alive[i] = True
            # clean stale tops before deciding placement
            while low and not alive[low[0][1]]:
                heappop(low)
            while high and not alive[high[0][1]]:
                heappop(high)
            if len_high and v >= high[0][0]:
                heappush(high, (v, i))
                heap_of[i] = 1
                sum_high += v
                len_high += 1
            else:
                heappush(low, (-v, i))
                heap_of[i] = 0
                sum_low += v
                len_low += 1
            # remove outgoing element (lazy: only sums/counts change now)
            out = i - x
            if out >= 0:
                alive[out] = False
                if heap_of[out] == 0:
                    sum_low -= nums[out]
                    len_low -= 1
                else:
                    sum_high -= nums[out]
                    len_high -= 1
            # rebalance: len_low == len_high or len_low == len_high + 1
            while len_high > len_low:
                while high and not alive[high[0][1]]:
                    heappop(high)
                nv, idx = heappop(high)
                sum_high -= nv
                len_high -= 1
                heappush(low, (-nv, idx))
                sum_low += nv
                len_low += 1
                heap_of[idx] = 0
            while len_low > len_high + 1:
                while low and not alive[low[0][1]]:
                    heappop(low)
                nv, idx = heappop(low)
                val = -nv
                sum_low -= val
                len_low -= 1
                heappush(high, (val, idx))
                sum_high += val
                len_high += 1
                heap_of[idx] = 1
            if i >= x - 1:
                while low and not alive[low[0][1]]:
                    heappop(low)
                med = -low[0][0]
                total = sum_low + sum_high
                # elements in low <= med <= elements in high
                cost[i - x + 1] = (sum_high - med * len_high) + (med * len_low - sum_low)

        # DP: dp_j[i] = min cost using exactly at most j windows within prefix i
        INF = float('inf')
        dp = [0] * (n + 1)
        for _ in range(k):
            ndp = [INF] * (n + 1)
            best = INF
            for i in range(x, n + 1):
                cand = dp[i - x] + cost[i - x]
                if cand < best:
                    best = cand
                prev = ndp[i - 1]
                ndp[i] = prev if prev < best else best
            dp = ndp
        return dp[n]