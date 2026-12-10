from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m = len(coins)
        n = len(coins[0])
        NEG = float('-inf')

        # dp[i][j][k] = max coins reaching (i,j) using at most k neutralizations
        dp = [[[NEG] * 3 for _ in range(n)] for __ in range(m)]

        c = coins[0][0]
        if c >= 0:
            dp[0][0][0] = dp[0][0][1] = dp[0][0][2] = c
        else:
            dp[0][0][0] = c
            dp[0][0][1] = 0
            dp[0][0][2] = 0

        for i in range(m):
            for j in range(n):
                if i == 0 and j == 0:
                    continue
                c = coins[i][j]
                best = [NEG, NEG, NEG]
                if i > 0:
                    for k in range(3):
                        if dp[i - 1][j][k] > best[k]:
                            best[k] = dp[i - 1][j][k]
                if j > 0:
                    for k in range(3):
                        if dp[i][j - 1][k] > best[k]:
                            best[k] = dp[i][j - 1][k]
                for k in range(3):
                    if best[k] == NEG:
                        continue
                    # no neutralization at this cell
                    val = best[k] + c
                    if val > dp[i][j][k]:
                        dp[i][j][k] = val
                    # neutralize at this cell (only beneficial/useful for negative cell)
                    if c < 0 and k >= 1 and best[k - 1] != NEG:
                        val = best[k - 1] + 0
                        if val > dp[i][j][k]:
                            dp[i][j][k] = val

        return max(dp[m - 1][n - 1])
