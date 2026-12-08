from typing import List


class Solution:
    def maximumAmount(self, coins: List[List[int]]) -> int:
        m, n = len(coins), len(coins[0])
        NEG = float('-inf')
        # dp[j][k] = max coins reaching cell (row, j) with k neutralizations used
        dp = [[NEG] * 3 for _ in range(n)]
        v = coins[0][0]
        dp[0][0] = v
        if v < 0:
            dp[0][1] = 0
        # first row
        for col in range(1, n):
            v = coins[0][col]
            prev = dp[col - 1]
            for k in range(3):
                if prev[k] == NEG:
                    continue
                if v >= 0:
                    dp[col][k] = max(dp[col][k], prev[k] + v)
                else:
                    dp[col][k] = max(dp[col][k], prev[k] + v)
                    if k < 2:
                        dp[col][k + 1] = max(dp[col][k + 1], prev[k])
        for row in range(1, m):
            ndp = [[NEG] * 3 for _ in range(n)]
            for col in range(n):
                v = coins[row][col]
                best = [NEG] * 3
                # from above
                up = dp[col]
                # from left
                for k in range(3):
                    if up[k] > best[k]:
                        best[k] = up[k]
                    if col > 0:
                        lk = ndp[col - 1]
                        if lk[k] > best[k]:
                            best[k] = lk[k]
                for k in range(3):
                    b = best[k]
                    if b == NEG:
                        continue
                    if v >= 0:
                        if b + v > ndp[col][k]:
                            ndp[col][k] = b + v
                    else:
                        if b + v > ndp[col][k]:
                            ndp[col][k] = b + v
                        if k < 2 and b > ndp[col][k + 1]:
                            ndp[col][k + 1] = b
            dp = ndp
        return max(dp[n - 1])