from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float("-inf")
        # dp[k] per cell: best profit arriving at cell (i, j) with k robberies
        # neutralized so far, cell (i, j)'s value already applied.
        # prev[j] is a list of 3 values; cur similarly.
        prev = None
        cur = [None] * n
        for i in range(m):
            for j in range(n):
                c = coins[i][j]
                res = [NEG, NEG, NEG]
                if i == 0 and j == 0:
                    # start cell: gain, or neutralize if robber (uses one charge)
                    res[0] = c
                    if c < 0:
                        res[1] = 0
                else:
                    best = [NEG, NEG, NEG]
                    if i > 0:
                        p = prev[j]
                        for k in range(3):
                            if p[k] > best[k]:
                                best[k] = p[k]
                    if j > 0:
                        q = cur[j - 1]
                        for k in range(3):
                            if q[k] > best[k]:
                                best[k] = q[k]
                    if best[0] == NEG:
                        cur[j] = res
                        continue
                    if c >= 0:
                        for k in range(3):
                            if best[k] != NEG:
                                res[k] = best[k] + c
                    else:
                        for k in range(3):
                            if best[k] != NEG:
                                res[k] = best[k] + c
                        # neutralize this cell's robber
                        for k in range(2):
                            if best[k] != NEG and best[k] > res[k + 1]:
                                res[k + 1] = best[k]
                cur[j] = res
            prev = cur
            cur = [None] * n
        return max(prev[n - 1])