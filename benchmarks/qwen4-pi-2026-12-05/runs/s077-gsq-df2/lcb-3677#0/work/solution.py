from typing import List

class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float('-inf')
        # dp[k][j]: best profit reaching cell (i, j) using at most k neutralizations
        dp = [[NEG] * n for _ in range(3)]
        for i in range(m):
            ndp = [[NEG] * n for _ in range(3)]
            for j in range(n):
                v = coins[i][j]
                if i == 0 and j == 0:
                    prev = [0, 0, 0]
                else:
                    prev = [NEG] * 3
                    for k in range(3):
                        if i > 0 and dp[k][j] > prev[k]:
                            prev[k] = dp[k][j]
                        if j > 0 and ndp[k][j - 1] > prev[k]:
                            prev[k] = ndp[k][j - 1]
                if prev[0] == NEG:
                    continue
                for k in range(3):
                    if v >= 0:
                        ndp[k][j] = prev[k] + v
                    else:
                        ndp[k][j] = prev[k] + v  # robbed here
                        if k > 0 and prev[k - 1] > NEG:
                            ndp[k][j] = max(ndp[k][j], prev[k - 1])  # neutralized here
            dp = ndp
        return dp[2][n - 1]