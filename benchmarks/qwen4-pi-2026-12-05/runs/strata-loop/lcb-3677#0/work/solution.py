from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float("-inf")
        # dp[k]: best profit at current row, column j, having used k neutralizations
        # First initialize dp for row 0.
        dp = [[NEG] * 3 for _ in range(n)]
        c = coins[0][0]
        if c >= 0:
            dp[0][0] = c
        else:
            dp[0][0] = c   # robbed
            dp[0][1] = 0   # neutralized
        for j in range(1, n):
            c = coins[0][j]
            for k in range(3):
                prev = dp[j - 1]
                if prev[k] == NEG:
                    continue
                if c >= 0:
                    v = prev[k] + c
                    if v > dp[j][k]:
                        dp[j][k] = v
                else:
                    v = prev[k] + c
                    if v > dp[j][k]:
                        dp[j][k] = v
                    if k + 1 < 3 and prev[k] > dp[j][k + 1]:
                        dp[j][k + 1] = prev[k]  # neutralize robber

        for i in range(1, m):
            ndp = [[NEG] * 3 for _ in range(n)]
            # first column: only from above, plus this cell's value
            c0 = coins[i][0]
            for k in range(3):
                v = dp[0][k]
                if v == NEG:
                    continue
                if c0 >= 0:
                    if v + c0 > ndp[0][k]:
                        ndp[0][k] = v + c0
                else:
                    if v + c0 > ndp[0][k]:
                        ndp[0][k] = v + c0
                    if k + 1 < 3 and v > ndp[0][k + 1]:
                        ndp[0][k + 1] = v  # neutralize robber
            for j in range(1, n):
                c = coins[i][j]
                for k in range(3):
                    best = dp[j][k]      # from above
                    left = ndp[j - 1][k]  # from left
                    if left > best:
                        best = left
                    if best == NEG:
                        continue
                    if c >= 0:
                        v = best + c
                        if v > ndp[j][k]:
                            ndp[j][k] = v
                    else:
                        v = best + c
                        if v > ndp[j][k]:
                            ndp[j][k] = v
                        if k + 1 < 3 and best > ndp[j][k + 1]:
                            ndp[j][k + 1] = best  # neutralize robber
            dp = ndp
        return max(dp[n - 1])