from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m = len(coins)
        n = len(coins[0])
        NEG = -10**18

        # dp[k][i][j] = maximum coins reaching (i, j) using exactly k
        # neutralizations (k in 0..2)
        dp = [[[NEG] * n for _ in range(m)] for _ in range(3)]

        c = coins[0][0]
        if c >= 0:
            dp[0][0][0] = c
        else:
            dp[0][0][0] = c   # let the robber steal
            dp[1][0][0] = 0    # neutralize the robber

        for i in range(m):
            for j in range(n):
                if i == 0 and j == 0:
                    continue
                c = coins[i][j]
                top = [NEG, NEG, NEG]
                left = [NEG, NEG, NEG]
                if i > 0:
                    for k in range(3):
                        top[k] = dp[k][i - 1][j]
                if j > 0:
                    for k in range(3):
                        left[k] = dp[k][i][j - 1]
                for k in range(3):
                    best = top[k] if top[k] > left[k] else left[k]
                    if c >= 0:
                        if best > NEG // 2:
                            dp[k][i][j] = best + c
                    else:
                        # do not neutralize: take the theft
                        cand = NEG
                        if best > NEG // 2:
                            cand = best + c
                        # neutralize (consumes one allowed neutralization)
                        if k >= 1:
                            b = top[k - 1] if top[k - 1] > left[k - 1] else left[k - 1]
                            if b > NEG // 2:
                                if b > cand:
                                    cand = b
                        dp[k][i][j] = cand

        return max(dp[0][m - 1][n - 1], dp[1][m - 1][n - 1], dp[2][m - 1][n - 1])
