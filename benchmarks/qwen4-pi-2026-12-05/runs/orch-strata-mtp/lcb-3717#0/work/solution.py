from typing import List
import heapq


class Solution:
    def minOperations(self, nums: List[int], x: int, k: int) -> int:
        n = len(nums)
        m = n - x + 1  # number of possible windows
        cost = [0] * m

        # Sliding-window median via two heaps with lazy deletion.
        # low  = max-heap (values negated) holding the lower half
        # high = min-heap holding the upper half
        # Invariant: len(low) == len(high) or len(low) == len(high) + 1
        low: List[int] = []
        high: List[int] = []
        low_del = {}
        high_del = {}
        low_size = 0
        high_size = 0
        sum_low = 0
        sum_high = 0
        heappush = heapq.heappush
        heappop = heapq.heappop

        for i in range(n):
            v = nums[i]

            # Clean tops so comparisons/median extraction are valid.
            while low:
                t = -low[0]
                c = low_del.get(t, 0)
                if c:
                    low_del[t] = c - 1
                    heappop(low)
                else:
                    break
            while high:
                t = high[0]
                c = high_del.get(t, 0)
                if c:
                    high_del[t] = c - 1
                    heappop(high)
                else:
                    break

            # Insert v into the proper half.
            if low_size == 0 or v <= -low[0]:
                heappush(low, -v)
                low_size += 1
                sum_low += v
            else:
                heappush(high, v)
                high_size += 1
                sum_high += v

            # Remove the element leaving the window.
            if i >= x:
                w = nums[i - x]
                if low_size and w <= -low[0]:
                    low_size -= 1
                    sum_low -= w
                    low_del[w] = low_del.get(w, 0) + 1
                else:
                    high_size -= 1
                    sum_high -= w
                    high_del[w] = high_del.get(w, 0) + 1

            # Rebalance (at most one move needed per step).
            if low_size > high_size + 1:
                t = -low[0]
                heappop(low)
                low_size -= 1
                sum_low -= t
                heappush(high, t)
                high_size += 1
                sum_high += t
            elif high_size > low_size:
                t = high[0]
                heappop(high)
                high_size -= 1
                sum_high -= t
                heappush(low, -t)
                low_size += 1
                sum_low += t

            # Cost of window ending at i: sum |a - median|
            if i >= x - 1:
                while low:
                    t = -low[0]
                    c = low_del.get(t, 0)
                    if c:
                        low_del[t] = c - 1
                        heappop(low)
                    else:
                        break
                med = -low[0]
                cost[i - x + 1] = (
                    med * low_size - sum_low + sum_high - med * high_size
                )

        # DP: dp[j][i] = min cost using j non-overlapping windows among first i
        # elements. dp[j][i] = min(dp[j][i-1], dp[j-1][i-x] + cost[i-x]).
        BIG = 10 ** 18
        prev = [0] * (n + 1)  # dp[0][i] = 0
        for _ in range(k):
            cur = [BIG] * (n + 1)
            best = BIG
            for i in range(1, n + 1):
                if i >= x:
                    p = prev[i - x]
                    if p < BIG:
                        c = p + cost[i - x]
                        if c < best:
                            best = c
                cur[i] = best
            prev = cur

        return prev[n]